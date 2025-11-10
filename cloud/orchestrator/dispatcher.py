"""Agent dispatcher responsible for orchestrating analysis flow."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, Iterable, Optional

from shared.utils import timestamp_now

from .consensus import ByzantineConsensus
from .queue import CaptureJob, QueueManager


class AgentDispatcher:
    def __init__(
        self,
        *,
        consensus: ByzantineConsensus,
        repository,
        agent_registry,
    ) -> None:
        self.consensus = consensus
        self.repository = repository
        self.agent_registry = agent_registry
        self._worker_task: Optional[asyncio.Task] = None

    def start(self, queue: QueueManager) -> None:
        if self._worker_task is None:
            loop = asyncio.get_event_loop()
            self._worker_task = loop.create_task(self._worker(queue))

    async def shutdown(self) -> None:
        if self._worker_task:
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:  # pragma: no cover - shutdown path
                pass

    async def _worker(self, queue: QueueManager) -> None:
        while queue.running:
            job = await queue.dequeue()
            try:
                if job.payload.get("__sentinel__"):
                    return
                await self.process_capture(job)
            finally:
                queue.mark_done()

    async def process_capture(self, job: CaptureJob) -> Dict[str, Any]:
        session = job.payload
        session_hash = session.get("session_hash")
        session.setdefault("metadata", {})["received_at"] = timestamp_now()
        self.repository.store_session(session)

        agent_outputs = await self._run_agents(session)
        consensus_result = self.consensus.achieve_consensus(agent_outputs)
        self.repository.store_consensus(session_hash, consensus_result, agent_outputs)

        return {
            "session_hash": session_hash,
            "agents": list(agent_outputs.keys()),
            "consensus": consensus_result,
        }

    async def _run_agents(self, session: Dict[str, Any]) -> Dict[str, Any]:
        registry = self.agent_registry
        if not registry:
            return {}

        tasks = {
            name: asyncio.create_task(agent.analyze(session))
            for name, agent in registry.items()
        }
        results = {}
        for name, task in tasks.items():
            try:
                results[name] = await task
            except Exception as exc:  # pragma: no cover - failure path
                results[name] = {"error": str(exc), "confidence": 0.0}
        return results
