"""LLM client with support for multiple providers."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from shared.utils.logging import get_logger

logger = get_logger(__name__)

try:
    import openai
    from tenacity import retry, stop_after_attempt, wait_exponential
except ImportError:  # pragma: no cover
    openai = None
    # Define dummy decorator if tenacity not available
    def retry(*args, **kwargs):
        def decorator(func):
            return func
        return decorator
    stop_after_attempt = lambda x: None
    wait_exponential = lambda **kwargs: None


@dataclass
class LLMConfig:
    """Configuration for LLM client."""

    provider: str = "openai"  # openai, anthropic, local
    model: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    max_tokens: int = 1500
    api_key: Optional[str] = None
    max_retries: int = 3


@dataclass
class LLMResponse:
    """Response from LLM."""

    content: str
    model: str
    tokens_used: int
    finish_reason: str


class LLMClient:
    """Client for calling LLM APIs with retry logic."""

    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig()

        # Get API key from config or environment
        if not self.config.api_key:
            self.config.api_key = os.environ.get("OPENAI_API_KEY")

        if self.config.provider == "openai":
            if not openai:
                logger.error("openai library not installed. Install with: pip install openai")
                raise ImportError("openai library required for OpenAI provider")

            if not self.config.api_key:
                logger.warning("OPENAI_API_KEY not set. LLM calls will fail.")
            else:
                openai.api_key = self.config.api_key
                logger.info("LLM client initialized with provider=%s, model=%s", self.config.provider, self.config.model)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def call(
        self,
        system_prompt: str,
        user_message: str | Dict[str, Any],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Call the LLM with system and user prompts.

        Args:
            system_prompt: System instructions
            user_message: User message (string or dict)
            temperature: Override default temperature
            max_tokens: Override default max tokens

        Returns:
            LLMResponse with content and metadata
        """
        if isinstance(user_message, dict):
            user_message = json.dumps(user_message, indent=2)

        temp = temperature if temperature is not None else self.config.temperature
        max_tok = max_tokens if max_tokens is not None else self.config.max_tokens

        logger.debug("Calling LLM: model=%s, temp=%.2f, max_tokens=%d", self.config.model, temp, max_tok)

        if self.config.provider == "openai":
            return self._call_openai(system_prompt, user_message, temp, max_tok)
        else:
            raise ValueError(f"Unsupported provider: {self.config.provider}")

    def _call_openai(self, system_prompt: str, user_message: str, temperature: float, max_tokens: int) -> LLMResponse:
        """Call OpenAI API."""
        try:
            response = openai.ChatCompletion.create(
                model=self.config.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )

            content = response.choices[0].message.content
            tokens = response.usage.total_tokens
            finish_reason = response.choices[0].finish_reason

            logger.info("LLM call successful: tokens=%d, finish_reason=%s", tokens, finish_reason)

            return LLMResponse(
                content=content,
                model=response.model,
                tokens_used=tokens,
                finish_reason=finish_reason,
            )

        except Exception as exc:
            logger.error("LLM call failed: %s", exc, exc_info=True)
            raise

    def call_with_json_response(
        self,
        system_prompt: str,
        user_message: str | Dict[str, Any],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Call LLM and parse response as JSON.

        Args:
            system_prompt: System instructions (should request JSON output)
            user_message: User message
            temperature: Override default temperature
            max_tokens: Override default max tokens

        Returns:
            Parsed JSON response

        Raises:
            json.JSONDecodeError: If response is not valid JSON
        """
        response = self.call(system_prompt, user_message, temperature, max_tokens)

        # Try to extract JSON from markdown code blocks
        content = response.content.strip()
        if content.startswith("```json"):
            content = content[7:]  # Remove ```json
        if content.startswith("```"):
            content = content[3:]  # Remove ```
        if content.endswith("```"):
            content = content[:-3]  # Remove closing ```

        try:
            return json.loads(content.strip())
        except json.JSONDecodeError as exc:
            logger.error("Failed to parse LLM response as JSON: %s", exc)
            logger.debug("Response content: %s", content)
            raise


# Global default client (lazy initialized)
_default_client: Optional[LLMClient] = None


def get_default_llm_client() -> LLMClient:
    """Get or create the default LLM client."""
    global _default_client
    if _default_client is None:
        _default_client = LLMClient()
    return _default_client
