"""Simple asynchronous queue manager for orchestrator events."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict


@dataclass
class CaptureJob:
    payload: Dict
    received_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class QueueManager:
    def __init__(self) -> None:
        self._queue: asyncio.Queue[CaptureJob] = asyncio.Queue()
        self._running = True

    async def enqueue_capture(self, payload: Dict) -> CaptureJob:
        job = CaptureJob(payload=payload)
        await self._queue.put(job)
        return job

    async def dequeue(self) -> CaptureJob:
        return await self._queue.get()

    def mark_done(self) -> None:
        self._queue.task_done()

    def stop(self) -> None:
        self._running = False
        # Wake up potential consumers waiting on the queue
        self._queue.put_nowait(CaptureJob(payload={"__sentinel__": True}))

    @property
    def running(self) -> bool:
        return self._running

    def qsize(self) -> int:
        return self._queue.qsize()
