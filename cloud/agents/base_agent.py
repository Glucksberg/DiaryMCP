from __future__ import annotations

import asyncio
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from cloud.llm import LLMClient, LLMConfig, get_agent_prompt
from shared.utils.logging import get_logger

logger = get_logger(__name__)


class BaseAgent(ABC):
    """Base agent providing async analyse entrypoint with optional LLM support."""

    name: str = "base"

    def __init__(self, use_llm: bool = True, llm_client: Optional[LLMClient] = None):
        """Initialize agent.

        Args:
            use_llm: Whether to use LLM for analysis (default: True if OPENAI_API_KEY set)
            llm_client: Optional LLM client instance (creates default if None)
        """
        # Determine if we should use LLM
        has_api_key = bool(os.environ.get("OPENAI_API_KEY"))
        self.use_llm = use_llm and has_api_key

        if self.use_llm:
            # Use model from env or default to gpt-5-mini
            model = os.environ.get("OPENAI_MODEL", "gpt-5-mini")
            self.llm_client = llm_client or LLMClient(LLMConfig(model=model, temperature=0.7))
            logger.info("Agent %s initialized with LLM support (model=%s)", self.name, model)
        else:
            self.llm_client = None
            if use_llm:
                logger.warning("Agent %s: OPENAI_API_KEY not set, falling back to heuristics", self.name)
            else:
                logger.info("Agent %s initialized with heuristics only", self.name)

    async def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, self._sync_analyze, context)
        result.setdefault("confidence", 0.5)
        result.setdefault("analysis", {})
        return result

    def _sync_analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Run analysis synchronously."""
        if self.use_llm and self.llm_client:
            return self._llm_analyze(context)
        else:
            return self._heuristic_analyze(context)

    def _llm_analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze using LLM."""
        try:
            logger.debug("Agent %s: Running LLM analysis", self.name)

            # Get agent-specific prompt
            system_prompt = get_agent_prompt(self.name)

            # Prepare context for LLM
            user_message = self._prepare_context_for_llm(context)

            # Call LLM
            response = self.llm_client.call_with_json_response(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.7,
            )

            # Calculate confidence from LLM response
            confidence = self._calculate_llm_confidence(response)

            logger.info("Agent %s: LLM analysis complete, confidence=%.2f", self.name, confidence)

            return {
                "analysis": response,
                "confidence": confidence,
            }

        except Exception as exc:
            logger.error("Agent %s: LLM analysis failed: %s, falling back to heuristics", self.name, exc)
            return self._heuristic_analyze(context)

    def _heuristic_analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze using heuristics (fallback)."""
        logger.debug("Agent %s: Running heuristic analysis", self.name)
        analysis = self.process(context)
        confidence = self.confidence(analysis)
        return {"analysis": analysis, "confidence": confidence}

    def _prepare_context_for_llm(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare context for LLM (can be overridden by subclasses).

        Default implementation sends full context but can be customized
        to send only relevant parts for each agent.
        """
        return context

    def _calculate_llm_confidence(self, response: Dict[str, Any]) -> float:
        """Calculate confidence from LLM response.

        Default implementation based on content richness.
        Can be overridden by subclasses.
        """
        # Count non-empty items in response
        item_count = 0
        for key, value in response.items():
            if isinstance(value, list):
                item_count += len(value)
            elif isinstance(value, dict):
                item_count += len(value)
            elif value:
                item_count += 1

        # Map to confidence score
        if item_count >= 10:
            return 0.9
        elif item_count >= 5:
            return 0.8
        elif item_count >= 2:
            return 0.7
        elif item_count >= 1:
            return 0.6
        else:
            return 0.3

    @abstractmethod
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Process context using heuristics (fallback method)."""
        raise NotImplementedError

    def confidence(self, analysis: Dict[str, Any]) -> float:
        """Calculate confidence for heuristic analysis."""
        return 0.6 if analysis else 0.2
