from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from shared.utils import ensure_directory, timestamp_now

from .models import AgentResultRecord, ConsensusRecord, SessionRecord


class DatabaseSessionRepository:
    """SQLite-backed repository. Suitable for small deployments."""

    def __init__(self, db_path: str | Path = "data/diarymcp.sqlite") -> None:
        self.db_path = Path(db_path)
        ensure_directory(self.db_path.parent)
        self._connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        self._initialize()

    def _initialize(self) -> None:
        cursor = self._connection.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                session_hash TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                stored_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS consensus (
                session_hash TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                stored_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS agent_results (
                session_hash TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                payload TEXT NOT NULL,
                PRIMARY KEY (session_hash, agent_name)
            );
            """
        )
        self._connection.commit()

    # ------------------------------------------------------------------

    def store_session(self, payload: Dict) -> SessionRecord:
        session_hash = payload.get("session_hash")
        if not session_hash:
            raise ValueError("session_hash é obrigatório")
        stored_at = timestamp_now()
        cursor = self._connection.cursor()
        cursor.execute(
            """
            INSERT INTO sessions(session_hash, payload, stored_at)
            VALUES (?, ?, ?)
            ON CONFLICT(session_hash) DO UPDATE SET
                payload = excluded.payload,
                stored_at = excluded.stored_at
            """,
            (session_hash, json.dumps(payload), stored_at),
        )
        self._connection.commit()
        return SessionRecord(session_hash=session_hash, payload=payload, stored_at=stored_at)

    def store_consensus(self, session_hash: str, payload: Dict, agent_results: Optional[Dict[str, Dict]] = None) -> ConsensusRecord:
        stored_at = timestamp_now()
        cursor = self._connection.cursor()
        cursor.execute(
            """
            INSERT INTO consensus(session_hash, payload, stored_at)
            VALUES (?, ?, ?)
            ON CONFLICT(session_hash) DO UPDATE SET
                payload = excluded.payload,
                stored_at = excluded.stored_at
            """,
            (session_hash, json.dumps(payload), stored_at),
        )
        if agent_results:
            for agent_name, result in agent_results.items():
                cursor.execute(
                    """
                    INSERT INTO agent_results(session_hash, agent_name, payload)
                    VALUES (?, ?, ?)
                    ON CONFLICT(session_hash, agent_name) DO UPDATE SET
                        payload = excluded.payload
                    """,
                    (session_hash, agent_name, json.dumps(result)),
                )
        self._connection.commit()
        return ConsensusRecord(session_hash=session_hash, payload=payload, stored_at=stored_at)

    # ------------------------------------------------------------------

    def get_session(self, session_hash: str) -> Optional[Dict]:
        cursor = self._connection.cursor()
        session_row = cursor.execute(
            "SELECT payload, stored_at FROM sessions WHERE session_hash = ?",
            (session_hash,),
        ).fetchone()
        if not session_row:
            return None

        consensus_row = cursor.execute(
            "SELECT payload, stored_at FROM consensus WHERE session_hash = ?",
            (session_hash,),
        ).fetchone()

        agent_rows = cursor.execute(
            "SELECT agent_name, payload FROM agent_results WHERE session_hash = ?",
            (session_hash,),
        ).fetchall()

        agents = {row["agent_name"]: json.loads(row["payload"]) for row in agent_rows}
        consensus_payload = json.loads(consensus_row["payload"]) if consensus_row else None

        return {
            "session": json.loads(session_row["payload"]),
            "consensus": consensus_payload,
            "agents": agents or None,
            "created_at": session_row["stored_at"],
        }

    def list_sessions(self, limit: int = 20, offset: int = 0) -> Tuple[List[Dict], int]:
        cursor = self._connection.cursor()
        total = cursor.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        rows = cursor.execute(
            """
            SELECT session_hash, payload, stored_at
            FROM sessions
            ORDER BY stored_at DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()

        items = []
        for row in rows:
            session_hash = row["session_hash"]
            consensus_row = cursor.execute(
                "SELECT payload FROM consensus WHERE session_hash = ?",
                (session_hash,),
            ).fetchone()
            agent_rows = cursor.execute(
                "SELECT agent_name, payload FROM agent_results WHERE session_hash = ?",
                (session_hash,),
            ).fetchall()
            items.append(
                {
                    "session": json.loads(row["payload"]),
                    "consensus": json.loads(consensus_row["payload"]) if consensus_row else None,
                    "agents": {r["agent_name"]: json.loads(r["payload"]) for r in agent_rows} if agent_rows else None,
                    "created_at": row["stored_at"],
                }
            )
        return items, total

    def close(self) -> None:
        self._connection.close()
