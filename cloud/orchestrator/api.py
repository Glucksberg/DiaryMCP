from __future__ import annotations

import os
from typing import Dict

from fastapi import FastAPI, HTTPException

from cloud.agents import AgentRegistry, build_default_agent_registry
from cloud.middleware import APIKeyMiddleware
from cloud.storage import DatabaseSessionRepository, InMemorySessionRepository
from shared.utils import ValidationError, validate_consensus_input, validate_session_payload
from shared.utils.logging import get_logger

from .consensus import ByzantineConsensus
from .dispatcher import AgentDispatcher
from .queue import CaptureJob, QueueManager

logger = get_logger(__name__)


class AppContext:
    def __init__(self) -> None:
        db_path = os.environ.get("DIARYMCP_DB_PATH", "data/diarymcp.sqlite")
        logger.info("Initializing AppContext with db_path=%s", db_path)

        try:
            self.repository = DatabaseSessionRepository(db_path)
            logger.info("Using DatabaseSessionRepository")
        except Exception as exc:  # fallback to in-memory (e.g., read-only FS)
            logger.warning("Failed to initialize DatabaseSessionRepository: %s. Falling back to InMemorySessionRepository", exc)
            self.repository = InMemorySessionRepository()

        self.queue = QueueManager()
        self.consensus = ByzantineConsensus()
        self.agent_registry: AgentRegistry = build_default_agent_registry()
        logger.info("Registered %d agents: %s", len(self.agent_registry), list(self.agent_registry.keys()))

        self.dispatcher = AgentDispatcher(
            consensus=self.consensus,
            repository=self.repository,
            agent_registry=self.agent_registry,
        )
        logger.info("AppContext initialized successfully")


app = FastAPI(title="DiaryMCP Orchestrator", version="0.1.0")

# Add authentication middleware
require_auth = os.environ.get("DIARYMCP_REQUIRE_AUTH", "true").lower() in ("true", "1", "yes")
app.add_middleware(APIKeyMiddleware, require_auth=require_auth)
logger.info("API Key authentication: %s", "enabled" if require_auth else "disabled")

context = AppContext()


@app.on_event("startup")
async def on_startup() -> None:
    logger.info("Starting DiaryMCP Orchestrator")
    context.dispatcher.start(context.queue)
    logger.info("Dispatcher started successfully")


@app.on_event("shutdown")
async def on_shutdown() -> None:
    logger.info("Shutting down DiaryMCP Orchestrator")
    context.queue.stop()
    await context.dispatcher.shutdown()
    repo = getattr(context, "repository", None)
    close = getattr(repo, "close", None)
    if callable(close):
        close()
    logger.info("Shutdown complete")


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok", "service": "orchestrator", "version": "v2"}


@app.post("/captures", status_code=202)
async def receive_capture(payload: Dict) -> Dict:
    session_hash = payload.get("session_hash", "unknown")
    logger.info("Received capture request for session_hash=%s", session_hash)

    try:
        validate_session_payload(payload)
    except ValidationError as exc:
        logger.warning("Validation failed for session_hash=%s: %s", session_hash, exc)
        raise HTTPException(status_code=400, detail=str(exc))

    job = await context.queue.enqueue_capture(payload)
    logger.info("Capture enqueued successfully for session_hash=%s, queue_size=%d", session_hash, context.queue.qsize())

    return {
        "accepted": True,
        "session_hash": session_hash,
        "queued_at": job.received_at.isoformat(),
    }


@app.get("/sessions")
async def list_sessions(limit: int = 20, offset: int = 0) -> Dict:
    logger.debug("Listing sessions with limit=%d, offset=%d", limit, offset)
    items, total = context.repository.list_sessions(limit=limit, offset=offset)
    logger.info("Retrieved %d sessions (total=%d)", len(items), total)
    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@app.get("/sessions/{session_hash}")
async def get_session(session_hash: str) -> Dict:
    logger.debug("Fetching session session_hash=%s", session_hash)
    record = context.repository.get_session(session_hash)
    if not record:
        logger.warning("Session not found: session_hash=%s", session_hash)
        raise HTTPException(status_code=404, detail="session not found")
    logger.info("Session retrieved: session_hash=%s", session_hash)
    return record


@app.post("/consensus/run")
async def run_consensus(body: Dict) -> Dict:
    logger.info("Running consensus for %d sessions", len(body.get("session_hashes", [])))

    try:
        validate_consensus_input(body)
    except ValidationError as exc:
        logger.warning("Consensus validation failed: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))

    results = []
    for session_hash in body["session_hashes"]:
        session_record = context.repository.get_session(session_hash)
        if not session_record:
            logger.warning("Session not found in consensus run: session_hash=%s", session_hash)
            continue
        job = CaptureJob(payload=session_record["session"])
        result = await context.dispatcher.process_capture(job)
        results.append(result)
        logger.debug("Processed consensus for session_hash=%s", session_hash)

    logger.info("Consensus run completed with %d results", len(results))
    return {"results": results}
