"""
Gerenciamento de sessão e memória de conversação.

Mantém histórico de conversas por usuário com:
- Timeout de sessão (30 min de inatividade)
- Limite de mensagens (últimas N mantidas)
- Persistência em SQLite
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

from shared.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class Message:
    """Uma mensagem na conversa."""
    role: str  # "user" ou "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    agent_type: Optional[str] = None
    metadata: Dict = field(default_factory=dict)


@dataclass
class Session:
    """Uma sessão de conversação."""
    session_id: str
    user_id: int
    messages: List[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)
    is_active: bool = True

    def add_message(self, role: str, content: str, agent_type: str = None):
        """Adiciona mensagem à sessão."""
        self.messages.append(Message(
            role=role,
            content=content,
            agent_type=agent_type
        ))
        self.last_activity = datetime.now()

    def get_history(self, limit: int = 10) -> List[Dict[str, str]]:
        """Retorna histórico formatado para o LLM."""
        recent = self.messages[-limit:] if len(self.messages) > limit else self.messages
        return [
            {"role": m.role, "content": m.content}
            for m in recent
        ]


class SessionManager:
    """
    Gerenciador de sessões de conversação.

    Funcionalidades:
    - Cria/recupera sessões por usuário
    - Timeout automático (30 min)
    - Persistência em SQLite
    - Limite de mensagens por sessão
    """

    SESSION_TIMEOUT_MINUTES = 30
    MAX_MESSAGES_PER_SESSION = 50

    def __init__(self, diary_path: str | Path):
        self.diary_path = Path(diary_path)
        self.db_path = self.diary_path / "sessions.db"
        self._sessions_cache: Dict[int, Session] = {}
        self._init_database()

    def _init_database(self):
        """Inicializa o banco de dados SQLite."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Tabela de sessões
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                last_activity TEXT NOT NULL,
                is_active INTEGER DEFAULT 1
            )
        """)

        # Tabela de mensagens
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                agent_type TEXT,
                metadata TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        """)

        # Índices
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_user
            ON sessions(user_id, is_active, last_activity)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_session
            ON messages(session_id)
        """)

        conn.commit()
        conn.close()
        logger.debug("Database de sessões inicializado: %s", self.db_path)

    def get_or_create_session(self, user_id: int) -> Session:
        """
        Obtém sessão ativa do usuário ou cria uma nova.

        Uma sessão é considerada expirada se:
        - last_activity > SESSION_TIMEOUT_MINUTES atrás
        """
        # Verificar cache primeiro
        if user_id in self._sessions_cache:
            session = self._sessions_cache[user_id]
            if self._is_session_active(session):
                return session

        # Buscar no banco
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cutoff = datetime.now() - timedelta(minutes=self.SESSION_TIMEOUT_MINUTES)

        cursor.execute("""
            SELECT session_id, user_id, created_at, last_activity, is_active
            FROM sessions
            WHERE user_id = ? AND is_active = 1 AND last_activity > ?
            ORDER BY last_activity DESC
            LIMIT 1
        """, (user_id, cutoff.isoformat()))

        row = cursor.fetchone()

        if row:
            # Sessão encontrada - carregar mensagens
            session = Session(
                session_id=row[0],
                user_id=row[1],
                created_at=datetime.fromisoformat(row[2]),
                last_activity=datetime.fromisoformat(row[3]),
                is_active=bool(row[4])
            )

            # Carregar mensagens
            cursor.execute("""
                SELECT role, content, timestamp, agent_type, metadata
                FROM messages
                WHERE session_id = ?
                ORDER BY timestamp ASC
            """, (session.session_id,))

            for msg_row in cursor.fetchall():
                session.messages.append(Message(
                    role=msg_row[0],
                    content=msg_row[1],
                    timestamp=datetime.fromisoformat(msg_row[2]),
                    agent_type=msg_row[3],
                    metadata=json.loads(msg_row[4]) if msg_row[4] else {}
                ))

            conn.close()
            logger.info("Sessão recuperada: %s (msgs: %d)", session.session_id[:8], len(session.messages))
        else:
            conn.close()
            # Criar nova sessão
            session = self._create_session(user_id)

        # Atualizar cache
        self._sessions_cache[user_id] = session
        return session

    def _create_session(self, user_id: int) -> Session:
        """Cria uma nova sessão."""
        session = Session(
            session_id=str(uuid.uuid4()),
            user_id=user_id
        )

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO sessions (session_id, user_id, created_at, last_activity, is_active)
            VALUES (?, ?, ?, ?, 1)
        """, (
            session.session_id,
            session.user_id,
            session.created_at.isoformat(),
            session.last_activity.isoformat()
        ))

        conn.commit()
        conn.close()

        logger.info("Nova sessão criada: %s para user %d", session.session_id[:8], user_id)
        return session

    def _is_session_active(self, session: Session) -> bool:
        """Verifica se uma sessão ainda está ativa."""
        if not session.is_active:
            return False

        cutoff = datetime.now() - timedelta(minutes=self.SESSION_TIMEOUT_MINUTES)
        return session.last_activity > cutoff

    def add_message(
        self,
        user_id: int,
        role: str,
        content: str,
        agent_type: str = None,
        metadata: Dict = None
    ):
        """Adiciona mensagem à sessão do usuário."""
        session = self.get_or_create_session(user_id)

        # Adicionar à sessão em memória
        msg = Message(
            role=role,
            content=content,
            agent_type=agent_type,
            metadata=metadata or {}
        )
        session.messages.append(msg)
        session.last_activity = datetime.now()

        # Limitar mensagens
        if len(session.messages) > self.MAX_MESSAGES_PER_SESSION:
            session.messages = session.messages[-self.MAX_MESSAGES_PER_SESSION:]

        # Persistir
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO messages (session_id, role, content, timestamp, agent_type, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            session.session_id,
            role,
            content,
            msg.timestamp.isoformat(),
            agent_type,
            json.dumps(metadata) if metadata else None
        ))

        cursor.execute("""
            UPDATE sessions SET last_activity = ? WHERE session_id = ?
        """, (session.last_activity.isoformat(), session.session_id))

        conn.commit()
        conn.close()

    def get_conversation_history(self, user_id: int, limit: int = 10) -> List[Dict[str, str]]:
        """Obtém histórico de conversa formatado para o LLM."""
        session = self.get_or_create_session(user_id)
        return session.get_history(limit)

    def clear_session(self, user_id: int):
        """Limpa a sessão do usuário (força nova sessão)."""
        if user_id in self._sessions_cache:
            del self._sessions_cache[user_id]

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE sessions SET is_active = 0
            WHERE user_id = ? AND is_active = 1
        """, (user_id,))

        conn.commit()
        conn.close()

        logger.info("Sessão limpa para user %d", user_id)

    def get_session_info(self, user_id: int) -> Dict:
        """Retorna informações sobre a sessão atual."""
        session = self.get_or_create_session(user_id)

        return {
            "session_id": session.session_id[:8],
            "created_at": session.created_at.isoformat(),
            "last_activity": session.last_activity.isoformat(),
            "message_count": len(session.messages),
            "is_active": session.is_active,
            "timeout_minutes": self.SESSION_TIMEOUT_MINUTES
        }

    def cleanup_old_sessions(self, days: int = 7):
        """Remove sessões antigas (manutenção)."""
        cutoff = datetime.now() - timedelta(days=days)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Primeiro, identificar sessões antigas
        cursor.execute("""
            SELECT session_id FROM sessions
            WHERE last_activity < ?
        """, (cutoff.isoformat(),))

        old_sessions = [row[0] for row in cursor.fetchall()]

        if old_sessions:
            # Deletar mensagens
            placeholders = ",".join("?" * len(old_sessions))
            cursor.execute(f"""
                DELETE FROM messages WHERE session_id IN ({placeholders})
            """, old_sessions)

            # Deletar sessões
            cursor.execute(f"""
                DELETE FROM sessions WHERE session_id IN ({placeholders})
            """, old_sessions)

            conn.commit()
            logger.info("Limpeza: %d sessões antigas removidas", len(old_sessions))

        conn.close()
