"""Search engine for querying indexed diary entries."""

from __future__ import annotations

import pickle
import sqlite3
from pathlib import Path
from typing import List, Dict, Any

from shared.utils.logging import get_logger

logger = get_logger(__name__)

try:
    import faiss
    import numpy as np
    from sentence_transformers import SentenceTransformer
    SEARCH_AVAILABLE = True
except ImportError:
    SEARCH_AVAILABLE = False
    logger.warning(
        "Search dependencies not installed. "
        "Install with: pip install sentence-transformers faiss-cpu"
    )


class EntrySearcher:
    """Searches indexed diary entries using semantic similarity."""

    def __init__(self, diary_dir: str | Path, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize the searcher.

        Args:
            diary_dir: Path to .diary directory
            model_name: Name of sentence-transformers model (must match indexer)
        """
        if not SEARCH_AVAILABLE:
            raise ImportError(
                "Search dependencies not installed. "
                "Install with: pip install sentence-transformers faiss-cpu"
            )

        self.diary_dir = Path(diary_dir)
        self.index_dir = self.diary_dir / "search"

        # Paths
        self.db_path = self.index_dir / "entries.db"
        self.index_path = self.index_dir / "faiss.index"
        self.metadata_path = self.index_dir / "metadata.pkl"

        # Check if index exists
        if not self.index_path.exists():
            raise FileNotFoundError(
                f"Search index not found at {self.index_path}. "
                "Run indexing first: .diary/search.sh --index"
            )

        # Model
        self.model_name = model_name
        self.model = None

        # Index
        self.index = None
        self.metadata: List[Dict[str, Any]] = []

        self._load_index()
        logger.info("EntrySearcher initialized: %d entries indexed", len(self.metadata))

    def _load_model(self):
        """Load sentence transformer model."""
        if self.model is None:
            logger.info("Loading sentence-transformers model: %s", self.model_name)
            self.model = SentenceTransformer(self.model_name)

    def _load_index(self):
        """Load FAISS index and metadata."""
        try:
            self.index = faiss.read_index(str(self.index_path))
            with open(self.metadata_path, "rb") as f:
                self.metadata = pickle.load(f)
            logger.info("Loaded index: %d entries", len(self.metadata))
        except Exception as exc:
            raise RuntimeError(f"Failed to load search index: {exc}") from exc

    def search(
        self,
        query: str,
        top_k: int = 10,
        filters: Dict[str, Any] | None = None
    ) -> List[Dict[str, Any]]:
        """Search for entries matching the query.

        Args:
            query: Search query text
            top_k: Number of results to return
            filters: Optional filters (e.g., {"branch": "main", "min_files": 5})

        Returns:
            List of matching entries with scores, sorted by relevance
        """
        # Generate query embedding
        self._load_model()
        query_embedding = self.model.encode([query])[0]

        # Search FAISS index
        # We'll search for more results than needed to allow for filtering
        search_k = min(top_k * 3, len(self.metadata))
        distances, indices = self.index.search(
            np.array([query_embedding], dtype=np.float32),
            search_k
        )

        # Build results
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx == -1:  # FAISS returns -1 for empty results
                continue

            meta = self.metadata[idx]

            # Apply filters
            if filters:
                if "branch" in filters and meta.get("branch") != filters["branch"]:
                    continue
                if "min_files" in filters and meta.get("files_changed", 0) < filters["min_files"]:
                    continue
                if "message_contains" in filters:
                    msg = meta.get("message", "").lower()
                    if filters["message_contains"].lower() not in msg:
                        continue

            # Calculate similarity score (convert L2 distance to similarity)
            # Lower distance = higher similarity
            similarity = 1.0 / (1.0 + distance)

            result = {
                "entry_id": meta["entry_id"],
                "timestamp": meta["timestamp"],
                "message": meta["message"],
                "branch": meta["branch"],
                "commit_hash": meta["commit_hash"],
                "files_changed": meta["files_changed"],
                "file_path": meta["file_path"],
                "similarity_score": float(similarity),
                "preview": meta.get("searchable_text", ""),
            }
            results.append(result)

            if len(results) >= top_k:
                break

        logger.info("Search complete: query='%s', found=%d results", query, len(results))
        return results

    def get_entry_by_id(self, entry_id: str) -> Dict[str, Any] | None:
        """Get full entry data by entry ID.

        Args:
            entry_id: Entry ID to retrieve

        Returns:
            Entry metadata or None if not found
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT entry_id, timestamp, message, branch, commit_hash, files_changed, file_path
            FROM entries
            WHERE entry_id = ?
        """, (entry_id,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                "entry_id": row[0],
                "timestamp": row[1],
                "message": row[2],
                "branch": row[3],
                "commit_hash": row[4],
                "files_changed": row[5],
                "file_path": row[6],
            }
        return None

    def get_recent_entries(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most recent entries.

        Args:
            limit: Number of entries to return

        Returns:
            List of recent entries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT entry_id, timestamp, message, branch, commit_hash, files_changed, file_path
            FROM entries
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))

        results = []
        for row in cursor.fetchall():
            results.append({
                "entry_id": row[0],
                "timestamp": row[1],
                "message": row[2],
                "branch": row[3],
                "commit_hash": row[4],
                "files_changed": row[5],
                "file_path": row[6],
            })

        conn.close()
        return results
