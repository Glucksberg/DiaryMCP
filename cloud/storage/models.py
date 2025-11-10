from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class SessionRecord:
    session_hash: str
    payload: Dict[str, Any]
    stored_at: str


@dataclass
class AgentResultRecord:
    session_hash: str
    agent_name: str
    payload: Dict[str, Any]


@dataclass
class ConsensusRecord:
    session_hash: str
    payload: Dict[str, Any]
    stored_at: str
