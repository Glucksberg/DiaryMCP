"""Memory retriever for conversational agents with RAG."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class SessionMatch:
    """A matching session from semantic search."""
    entry_id: str
    timestamp: str
    message: Optional[str]
    branch: Optional[str]
    commit_hash: Optional[str]
    files_changed: int
    file_path: str
    similarity_score: float
    preview: str


@dataclass
class PlayerData:
    """Player data from the RPG system."""
    user_id: int
    xp: int = 0
    level: int = 1
    player_class: str = "NOVATO"
    achievements: List[str] = field(default_factory=list)
    recent_moods: List[Dict[str, Any]] = field(default_factory=list)
    challenges: List[Dict[str, Any]] = field(default_factory=list)
    wins: List[Dict[str, Any]] = field(default_factory=list)
    daily_actions: Dict[str, List[str]] = field(default_factory=dict)


@dataclass
class MemoryContext:
    """Combined memory context for agent prompts."""
    sessions: List[SessionMatch] = field(default_factory=list)
    player: Optional[PlayerData] = None
    recent_chats: List[Dict[str, Any]] = field(default_factory=list)


class MemoryRetriever:
    """Unified search across all memory sources for conversational agents."""

    def __init__(self, diary_path: str | Path):
        """Initialize the memory retriever.

        Args:
            diary_path: Path to the .diary directory
        """
        self.diary_path = Path(diary_path)
        self._searcher = None
        logger.info("MemoryRetriever initialized: diary_path=%s", diary_path)

    def _get_searcher(self):
        """Lazy load the EntrySearcher."""
        if self._searcher is None:
            try:
                from local.search.searcher import EntrySearcher
                self._searcher = EntrySearcher(self.diary_path)
            except FileNotFoundError:
                logger.warning("Search index not found. Semantic search unavailable.")
                return None
            except ImportError:
                logger.warning("Search dependencies not installed.")
                return None
        return self._searcher

    def search(
        self,
        query: str,
        user_id: Optional[int] = None,
        limit: int = 5
    ) -> MemoryContext:
        """Search all memory sources for relevant context.

        Args:
            query: Search query text
            user_id: Optional user ID to get player data
            limit: Number of session results to return

        Returns:
            MemoryContext with all relevant data
        """
        context = MemoryContext()

        # 1. Semantic search in sessions
        context.sessions = self._search_sessions(query, limit)

        # 2. Player data (moods, challenges, wins)
        if user_id:
            context.player = self._get_player_data(user_id)

        # 3. Recent chats (future - for now return empty)
        context.recent_chats = []

        logger.info(
            "Memory search complete: sessions=%d, player=%s",
            len(context.sessions),
            "yes" if context.player else "no"
        )

        return context

    def _search_sessions(self, query: str, limit: int) -> List[SessionMatch]:
        """Search indexed sessions using FAISS semantic search."""
        searcher = self._get_searcher()
        if searcher is None:
            return []

        try:
            results = searcher.search(query, top_k=limit)
            return [
                SessionMatch(
                    entry_id=r["entry_id"],
                    timestamp=r["timestamp"],
                    message=r.get("message"),
                    branch=r.get("branch"),
                    commit_hash=r.get("commit_hash"),
                    files_changed=r.get("files_changed", 0),
                    file_path=r["file_path"],
                    similarity_score=r["similarity_score"],
                    preview=r.get("preview", ""),
                )
                for r in results
            ]
        except Exception as exc:
            logger.error("Session search failed: %s", exc)
            return []

    def _get_player_data(self, user_id: int) -> Optional[PlayerData]:
        """Load player data from JSON file."""
        player_file = self.diary_path / "players" / f"{user_id}.json"

        if not player_file.exists():
            logger.debug("Player file not found: %s", player_file)
            return None

        try:
            with open(player_file) as f:
                data = json.load(f)

            # Get recent moods (last 7 days)
            recent_moods = []
            cutoff = datetime.now() - timedelta(days=7)
            for mood in data.get("mood_history", []):
                try:
                    ts = datetime.fromisoformat(mood["timestamp"])
                    if ts >= cutoff:
                        recent_moods.append(mood)
                except (KeyError, ValueError):
                    pass

            return PlayerData(
                user_id=data.get("user_id", user_id),
                xp=data.get("xp", 0),
                level=data.get("level", 1),
                player_class=data.get("class", "NOVATO"),
                achievements=data.get("achievements", []),
                recent_moods=recent_moods,
                challenges=data.get("challenges", []),
                wins=data.get("wins", []),
                daily_actions=data.get("daily_actions", {}),
            )

        except Exception as exc:
            logger.error("Failed to load player data: %s", exc)
            return None

    def get_entry_content(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Load full entry content from JSON file.

        Args:
            file_path: Path to entry JSON file

        Returns:
            Full entry data or None if not found
        """
        try:
            with open(file_path) as f:
                return json.load(f)
        except Exception as exc:
            logger.error("Failed to load entry %s: %s", file_path, exc)
            return None

    def get_recent_sessions(self, limit: int = 5) -> List[SessionMatch]:
        """Get most recent sessions without semantic search.

        Args:
            limit: Number of sessions to return

        Returns:
            List of recent sessions
        """
        searcher = self._get_searcher()
        if searcher is None:
            return []

        try:
            results = searcher.get_recent_entries(limit)
            return [
                SessionMatch(
                    entry_id=r["entry_id"],
                    timestamp=r["timestamp"],
                    message=r.get("message"),
                    branch=r.get("branch"),
                    commit_hash=r.get("commit_hash"),
                    files_changed=r.get("files_changed", 0),
                    file_path=r["file_path"],
                    similarity_score=1.0,  # Recent entries get max score
                    preview="",
                )
                for r in results
            ]
        except Exception as exc:
            logger.error("Failed to get recent sessions: %s", exc)
            return []
