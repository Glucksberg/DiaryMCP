"""Validation helpers for DiaryMCP v2 payloads."""

from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping


class ValidationError(ValueError):
    pass


REQUIRED_SESSION_FIELDS = {
    "session_hash",
    "metadata",
    "git",
    "files",
    "environment",
}


def _ensure_type(value: Any, expected_type: type, path: str) -> None:
    if not isinstance(value, expected_type):
        raise ValidationError(f"Field '{path}' must be {expected_type.__name__}")


def _ensure_keys(mapping: Mapping[str, Any], required: Iterable[str], path: str) -> None:
    missing = [key for key in required if key not in mapping]
    if missing:
        raise ValidationError(f"Missing required field(s) at '{path}': {', '.join(missing)}")


def validate_session_payload(payload: Dict[str, Any]) -> None:
    """Validate core shape of a session payload.

    This performs lightweight structural checks; deep schema validation can be
    added later using jsonschema if desired.
    """

    if not isinstance(payload, dict):
        raise ValidationError("Session payload must be an object")

    _ensure_keys(payload, REQUIRED_SESSION_FIELDS, path="root")

    metadata = payload["metadata"]
    _ensure_type(metadata, dict, "metadata")
    _ensure_keys(metadata, ["timestamp", "project"], "metadata")

    if not isinstance(payload["session_hash"], str) or len(payload["session_hash"]) < 6:
        raise ValidationError("session_hash must be a string with length >= 6")

    git_ctx = payload["git"]
    _ensure_type(git_ctx, dict, "git")
    _ensure_keys(git_ctx, ["branch", "recent_commits"], "git")

    files = payload["files"]
    _ensure_type(files, dict, "files")

    environment = payload["environment"]
    _ensure_type(environment, dict, "environment")


def validate_consensus_input(data: Dict[str, Any]) -> None:
    _ensure_type(data, dict, "root")
    _ensure_keys(data, ["session_hashes"], "root")
    hashes = data["session_hashes"]
    if not isinstance(hashes, list) or not hashes:
        raise ValidationError("session_hashes must be a non-empty list")
    for idx, value in enumerate(hashes):
        if not isinstance(value, str):
            raise ValidationError(f"session_hashes[{idx}] must be string")
