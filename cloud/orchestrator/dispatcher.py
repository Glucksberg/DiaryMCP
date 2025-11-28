"""Agent dispatcher responsible for orchestrating analysis flow."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, Iterable, Optional

from shared.utils import timestamp_now
from shared.utils.logging import get_logger

from .consensus import ByzantineConsensus
from .queue import CaptureJob, QueueManager

logger = get_logger(__name__)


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
            logger.info("Starting dispatcher worker")
            loop = asyncio.get_event_loop()
            self._worker_task = loop.create_task(self._worker(queue))
        else:
            logger.warning("Dispatcher worker already running")

    async def shutdown(self) -> None:
        if self._worker_task:
            logger.info("Shutting down dispatcher worker")
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:  # pragma: no cover - shutdown path
                logger.info("Dispatcher worker cancelled successfully")
        else:
            logger.debug("No dispatcher worker to shutdown")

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
        session_hash = session.get("session_hash", "unknown")
        logger.info("Processing capture for session_hash=%s", session_hash)

        session.setdefault("metadata", {})["received_at"] = timestamp_now()
        self.repository.store_session(session)
        logger.debug("Session stored in repository: session_hash=%s", session_hash)

        agent_outputs = await self._run_agents(session)
        logger.info("Agent analysis complete for session_hash=%s. Agents: %s", session_hash, list(agent_outputs.keys()))

        consensus_result = self.consensus.achieve_consensus(agent_outputs)
        logger.debug("Consensus achieved for session_hash=%s", session_hash)

        self.repository.store_consensus(session_hash, consensus_result, agent_outputs)
        logger.info("Capture processing complete for session_hash=%s", session_hash)

        return {
            "session_hash": session_hash,
            "agents": list(agent_outputs.keys()),
            "consensus": consensus_result,
        }

    async def _run_agents(self, session: Dict[str, Any]) -> Dict[str, Any]:
        registry = self.agent_registry
        if not registry:
            logger.warning("No agents registered in registry")
            return {}

        logger.debug("Running %d agents: %s", len(registry), list(registry.keys()))
        tasks = {
            name: asyncio.create_task(agent.analyze(session))
            for name, agent in registry.items()
        }
        results = {}
        for name, task in tasks.items():
            try:
                results[name] = await task
                logger.debug("Agent %s completed successfully", name)
            except Exception as exc:  # pragma: no cover - failure path
                logger.error("Agent %s failed with error: %s", name, exc, exc_info=True)
                results[name] = {"error": str(exc), "confidence": 0.0}
        return results
