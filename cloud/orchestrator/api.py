from __future__ import annotations

from typing import Dict

from fastapi import FastAPI, HTTPException

from shared.utils import ValidationError, validate_consensus_input, validate_session_payload

import os

from cloud.agents import AgentRegistry, build_default_agent_registry
from cloud.storage import DatabaseSessionRepository, InMemorySessionRepository

from .consensus import ByzantineConsensus
from .dispatcher import AgentDispatcher
from .queue import CaptureJob, QueueManager


class AppContext:
    def __init__(self) -> None:
        db_path = os.environ.get("DIARYMCP_DB_PATH", "data/diarymcp.sqlite")
        try:
            self.repository = DatabaseSessionRepository(db_path)
        except Exception:  # fallback to in-memory (e.g., read-only FS)
            self.repository = InMemorySessionRepository()
        self.queue = QueueManager()
        self.consensus = ByzantineConsensus()
        self.agent_registry: AgentRegistry = build_default_agent_registry()
        self.dispatcher = AgentDispatcher(
            consensus=self.consensus,
            repository=self.repository,
            agent_registry=self.agent_registry,
        )


app = FastAPI(title="DiaryMCP Orchestrator", version="0.1.0")
context = AppContext()


@app.on_event("startup")
async def on_startup() -> None:
    context.dispatcher.start(context.queue)


@app.on_event("shutdown")
async def on_shutdown() -> None:
    context.queue.stop()
    await context.dispatcher.shutdown()
    repo = getattr(context, "repository", None)
    close = getattr(repo, "close", None)
    if callable(close):
        close()


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok", "service": "orchestrator", "version": "v2"}


@app.post("/captures", status_code=202)
async def receive_capture(payload: Dict) -> Dict:
    try:
        validate_session_payload(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    job = await context.queue.enqueue_capture(payload)
    return {
        "accepted": True,
        "session_hash": payload.get("session_hash"),
        "queued_at": job.received_at.isoformat(),
    }


@app.get("/sessions")
async def list_sessions(limit: int = 20, offset: int = 0) -> Dict:
    items, total = context.repository.list_sessions(limit=limit, offset=offset)
    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@app.get("/sessions/{session_hash}")
async def get_session(session_hash: str) -> Dict:
    record = context.repository.get_session(session_hash)
    if not record:
        raise HTTPException(status_code=404, detail="session not found")
    return record


@app.post("/consensus/run")
async def run_consensus(body: Dict) -> Dict:
    try:
        validate_consensus_input(body)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    results = []
    for session_hash in body["session_hashes"]:
        session_record = context.repository.get_session(session_hash)
        if not session_record:
            continue
        job = CaptureJob(payload=session_record["session"])
        result = await context.dispatcher.process_capture(job)
        results.append(result)
    return {"results": results}
