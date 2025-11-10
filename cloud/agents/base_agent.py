from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseAgent(ABC):
    """Base agent providing async analyse entrypoint."""

    name: str = "base"

    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, self._sync_analyze, context)
        result.setdefault("confidence", 0.5)
        result.setdefault("analysis", {})
        return result

    def _sync_analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        analysis = self.process(context)
        confidence = self.confidence(analysis)
        return {"analysis": analysis, "confidence": confidence}

    @abstractmethod
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

    def confidence(self, analysis: Dict[str, Any]) -> float:
        return 0.6 if analysis else 0.2
