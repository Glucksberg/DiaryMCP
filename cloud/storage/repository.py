"""In-memory repository placeholder (will be replaced by persistent storage)."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from shared.utils import timestamp_now


class InMemorySessionRepository:
    def __init__(self) -> None:
        self._sessions: Dict[str, Dict] = {}
        self._consensus: Dict[str, Dict] = {}
        self._agent_results: Dict[str, Dict] = {}

    def store_session(self, session: Dict) -> None:
        session_hash = session.get("session_hash")
        if not session_hash:
            raise ValueError("session_hash obrigatório")
        payload = dict(session)
        payload.setdefault("metadata", {})["stored_at"] = timestamp_now()
        self._sessions[session_hash] = payload

    def store_consensus(self, session_hash: str, consensus: Dict, agent_results: Optional[Dict] = None) -> None:
        self._consensus[session_hash] = consensus
        if agent_results is not None:
            self._agent_results[session_hash] = agent_results

    def get_session(self, session_hash: str) -> Optional[Dict]:
        session = self._sessions.get(session_hash)
        if not session:
            return None
        return {
            "session": session,
            "consensus": self._consensus.get(session_hash),
            "agents": self._agent_results.get(session_hash),
            "created_at": session.get("metadata", {}).get("stored_at"),
        }

    def list_sessions(self, limit: int = 20, offset: int = 0) -> Tuple[List[Dict], int]:
        items = list(self._sessions.values())
        total = len(items)
        items.sort(key=lambda x: x.get("metadata", {}).get("stored_at", ""), reverse=True)
        slice_items = items[offset : offset + limit]
        result = [
            {
                "session": session,
                "consensus": self._consensus.get(session.get("session_hash")),
                "agents": self._agent_results.get(session.get("session_hash")),
                "created_at": session.get("metadata", {}).get("stored_at"),
            }
            for session in slice_items
        ]
        return result, total
