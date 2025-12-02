"""LLM client with support for multiple providers."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from shared.utils.logging import get_logger

logger = get_logger(__name__)

try:
    from openai import OpenAI
    from tenacity import retry, stop_after_attempt, wait_exponential
    OPENAI_AVAILABLE = True
except ImportError:  # pragma: no cover
    OpenAI = None
    OPENAI_AVAILABLE = False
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

    provider: str = "openai"  # openai, openrouter, anthropic
    model: str = "gpt-5-mini"  # GPT-5-mini (Aug 2025) - balanced performance/cost
    temperature: float = 0.7
    max_tokens: int = 4000  # Increased for complex JSON responses
    api_key: Optional[str] = None
    base_url: Optional[str] = None  # For OpenRouter or custom endpoints
    max_retries: int = 3


@dataclass
class LLMResponse:
    """Response from LLM."""

    content: str
    model: str
    tokens_used: int
    finish_reason: str
    tool_calls: Optional[List[Dict[str, Any]]] = None  # For function calling


class LLMClient:
    """Client for calling LLM APIs with retry logic."""

    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig()
        self.client = None

        # Get API key from config or environment
        if not self.config.api_key:
            if self.config.provider == "openrouter":
                self.config.api_key = os.environ.get("OPENROUTER_API_KEY")
            else:
                self.config.api_key = os.environ.get("OPENAI_API_KEY")

        # Set base URL for OpenRouter
        if self.config.provider == "openrouter" and not self.config.base_url:
            self.config.base_url = "https://openrouter.ai/api/v1"

        if self.config.provider in ["openai", "openrouter"]:
            if not OPENAI_AVAILABLE:
                logger.error("openai library not installed. Install with: pip install openai")
                raise ImportError("openai library required for OpenAI/OpenRouter provider")

            if not self.config.api_key:
                logger.warning("%s API key not set. LLM calls will fail.", self.config.provider.upper())
            else:
                # Initialize OpenAI client (works for both OpenAI and OpenRouter)
                self.client = OpenAI(
                    api_key=self.config.api_key,
                    base_url=self.config.base_url,
                )
                logger.info(
                    "LLM client initialized: provider=%s, model=%s, base_url=%s",
                    self.config.provider,
                    self.config.model,
                    self.config.base_url or "default"
                )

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

        if self.config.provider in ["openai", "openrouter"]:
            return self._call_openai(system_prompt, user_message, temp, max_tok)
        else:
            raise ValueError(f"Unsupported provider: {self.config.provider}")

    def _call_openai(self, system_prompt: str, user_message: str, temperature: float, max_tokens: int) -> LLMResponse:
        """Call OpenAI API (or OpenRouter with OpenAI-compatible API)."""
        try:
            if not self.client:
                raise ValueError("LLM client not initialized. Check API key configuration.")

            # Check if using GPT-5 models (different parameters)
            is_gpt5 = "gpt-5" in self.config.model.lower()

            # Build request parameters
            params = {
                "model": self.config.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
            }

            # GPT-5 models use different parameters
            if is_gpt5:
                # GPT-5 uses max_completion_tokens instead of max_tokens
                params["max_completion_tokens"] = max_tokens
                # GPT-5 only accepts temperature=1
                params["temperature"] = 1
            else:
                # Standard OpenAI parameters
                params["temperature"] = temperature
                params["max_tokens"] = max_tokens

            response = self.client.chat.completions.create(**params)

            content = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else 0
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

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def call_with_tools(
        self,
        system_prompt: str,
        user_message: str,
        tools: List[Dict[str, Any]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Call LLM with OpenAI Function Calling (tools).

        Args:
            system_prompt: System instructions
            user_message: User message
            tools: List of tool definitions in OpenAI format
            temperature: Override default temperature
            max_tokens: Override default max tokens

        Returns:
            LLMResponse with tool_calls if the model wants to use a tool
        """
        if not self.client:
            raise ValueError("LLM client not initialized. Check API key configuration.")

        temp = temperature if temperature is not None else self.config.temperature
        max_tok = max_tokens if max_tokens is not None else self.config.max_tokens

        logger.debug("Calling LLM with tools: model=%s, tools=%d", self.config.model, len(tools))

        try:
            # Build request with tools
            params = {
                "model": self.config.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "tools": tools,
                "tool_choice": "auto",  # Let model decide
            }

            # Handle GPT-5 vs standard models
            is_gpt5 = "gpt-5" in self.config.model.lower()
            if is_gpt5:
                params["max_completion_tokens"] = max_tok
                params["temperature"] = 1
            else:
                params["temperature"] = temp
                params["max_tokens"] = max_tok

            response = self.client.chat.completions.create(**params)

            message = response.choices[0].message
            tokens = response.usage.total_tokens if response.usage else 0
            finish_reason = response.choices[0].finish_reason

            # Extract tool calls if present
            tool_calls = None
            if message.tool_calls:
                tool_calls = []
                for tc in message.tool_calls:
                    tool_calls.append({
                        "id": tc.id,
                        "name": tc.function.name,
                        "arguments": json.loads(tc.function.arguments)
                    })
                logger.info("LLM requested tool calls: %s", [t["name"] for t in tool_calls])

            logger.info("LLM call with tools: tokens=%d, finish_reason=%s", tokens, finish_reason)

            return LLMResponse(
                content=message.content or "",
                model=response.model,
                tokens_used=tokens,
                finish_reason=finish_reason,
                tool_calls=tool_calls
            )

        except Exception as exc:
            logger.error("LLM call with tools failed: %s", exc, exc_info=True)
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
