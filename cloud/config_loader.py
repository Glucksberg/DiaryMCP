"""Configuration loader for cloud orchestrator."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

from cloud.llm import LLMClient, LLMConfig
from shared.utils.logging import get_logger

logger = get_logger(__name__)


def load_credentials(credentials_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load credentials from YAML file.

    Args:
        credentials_path: Path to credentials.yaml (auto-detect if None)

    Returns:
        Dictionary with credentials
    """
    if credentials_path is None:
        # Try multiple locations
        possible_paths = [
            Path.cwd() / ".diary" / "config" / "credentials.yaml",
            Path.cwd() / "config" / "credentials.yaml",
            Path.cwd() / "credentials.yaml",
        ]

        for path in possible_paths:
            if path.exists():
                credentials_path = path
                break

    if credentials_path is None or not Path(credentials_path).exists():
        logger.warning("Credentials file not found. Using environment variables only.")
        return {}

    try:
        with open(credentials_path, "r", encoding="utf-8") as f:
            creds = yaml.safe_load(f) or {}
        logger.info("Loaded credentials from %s", credentials_path)
        return creds
    except Exception as exc:
        logger.error("Failed to load credentials: %s", exc)
        return {}


def create_llm_client_from_config(
    credentials_path: Optional[Path] = None,
    provider_override: Optional[str] = None,
    model_override: Optional[str] = None,
) -> Optional[LLMClient]:
    """Create LLM client from credentials file.

    Args:
        credentials_path: Path to credentials.yaml
        provider_override: Override provider from file
        model_override: Override model from file

    Returns:
        Configured LLMClient or None if not configured
    """
    creds = load_credentials(credentials_path)
    llm_config = creds.get("llm", {})

    # Get provider (file -> override -> env -> default)
    provider = provider_override or llm_config.get("provider", "openai")

    # Get model
    model = model_override or llm_config.get("model", "gpt-4o-mini")

    # Get API key based on provider
    api_key = None
    base_url = None

    if provider == "openai":
        # Try: credentials file -> env variable
        api_key = llm_config.get("openai_api_key") or os.environ.get("OPENAI_API_KEY")
    elif provider == "openrouter":
        # Try: credentials file -> env variable
        api_key = llm_config.get("openrouter_api_key") or os.environ.get("OPENROUTER_API_KEY")
        base_url = "https://openrouter.ai/api/v1"

    if not api_key:
        logger.warning(
            "No API key found for provider '%s'. "
            "Set in credentials.yaml or environment variable (%s_API_KEY)",
            provider,
            provider.upper()
        )
        return None

    # Get optional parameters
    temperature = llm_config.get("temperature", 0.7)
    max_tokens = llm_config.get("max_tokens", 1500)

    # Create config
    config = LLMConfig(
        provider=provider,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=api_key,
        base_url=base_url,
    )

    try:
        client = LLMClient(config)
        logger.info(
            "Created LLM client: provider=%s, model=%s",
            provider,
            model
        )
        return client
    except Exception as exc:
        logger.error("Failed to create LLM client: %s", exc, exc_info=True)
        return None


def get_cloud_api_config(credentials_path: Optional[Path] = None) -> Dict[str, Any]:
    """Get cloud API configuration.

    Args:
        credentials_path: Path to credentials.yaml

    Returns:
        Dictionary with api_url, api_key, signing_key
    """
    creds = load_credentials(credentials_path)
    cloud_config = creds.get("cloud", {})

    return {
        "api_url": cloud_config.get("api_url", "http://localhost:8000"),
        "api_key": cloud_config.get("api_key"),
        "signing_key": cloud_config.get("signing_key"),
    }
