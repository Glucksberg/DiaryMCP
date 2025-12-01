"""Indexer for building semantic search index from diary entries."""

from __future__ import annotations

import json
import pickle
import sqlite3
from pathlib import Path
from typing import Dict, List, Any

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


class EntryIndexer:
    """Builds and maintains semantic search index for diary entries."""

    def __init__(self, diary_dir: str | Path, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize the indexer.

        Args:
            diary_dir: Path to .diary directory
            model_name: Name of sentence-transformers model to use
        """
        if not SEARCH_AVAILABLE:
            raise ImportError(
                "Search dependencies not installed. "
                "Install with: pip install sentence-transformers faiss-cpu"
            )

        self.diary_dir = Path(diary_dir)
        self.index_dir = self.diary_dir / "search"
        self.index_dir.mkdir(exist_ok=True)

        # Paths
        self.db_path = self.index_dir / "entries.db"
        self.index_path = self.index_dir / "faiss.index"
        self.metadata_path = self.index_dir / "metadata.pkl"

        # Model
        self.model_name = model_name
        self.model = None
        self.dimension = None

        # Index
        self.index = None
        self.metadata: List[Dict[str, Any]] = []

        logger.info("EntryIndexer initialized: diary_dir=%s, model=%s", diary_dir, model_name)

    def _load_model(self):
        """Load sentence transformer model."""
        if self.model is None:
            logger.info("Loading sentence-transformers model: %s", self.model_name)
            self.model = SentenceTransformer(self.model_name)
            self.dimension = self.model.get_sentence_embedding_dimension()
            logger.info("Model loaded: dimension=%d", self.dimension)

    def _init_db(self):
        """Initialize SQLite database for entry metadata."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_id TEXT UNIQUE NOT NULL,
                timestamp TEXT NOT NULL,
                message TEXT,
                branch TEXT,
                commit_hash TEXT,
                files_changed INTEGER,
                file_path TEXT NOT NULL,
                indexed_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp ON entries(timestamp)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_entry_id ON entries(entry_id)
        """)

        conn.commit()
        conn.close()
        logger.info("Database initialized: %s", self.db_path)

    def _load_index(self):
        """Load existing FAISS index and metadata."""
        if self.index_path.exists() and self.metadata_path.exists():
            try:
                self.index = faiss.read_index(str(self.index_path))
                with open(self.metadata_path, "rb") as f:
                    self.metadata = pickle.load(f)
                logger.info("Loaded existing index: %d entries", len(self.metadata))
            except Exception as exc:
                logger.warning("Failed to load index: %s. Creating new.", exc)
                self._create_new_index()
        else:
            self._create_new_index()

    def _create_new_index(self):
        """Create a new FAISS index."""
        self._load_model()
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
        logger.info("Created new FAISS index: dimension=%d", self.dimension)

    def _save_index(self):
        """Save FAISS index and metadata to disk."""
        faiss.write_index(self.index, str(self.index_path))
        with open(self.metadata_path, "wb") as f:
            pickle.dump(self.metadata, f)
        logger.info("Index saved: %d entries", len(self.metadata))

    def index_entry(self, entry_file: Path) -> bool:
        """Index a single diary entry.

        Args:
            entry_file: Path to entry JSON file

        Returns:
            True if indexed successfully, False otherwise
        """
        try:
            # Load entry
            with open(entry_file) as f:
                entry = json.load(f)

            entry_id = entry_file.stem

            # Check for enriched version (with cloud analysis)
            enriched_path = entry_file.parent.parent / "cache" / f"enriched_{entry_file.name}"
            if enriched_path.exists():
                try:
                    with open(enriched_path) as f:
                        enriched = json.load(f)
                    # Merge enriched data (cloud_analysis)
                    entry.update(enriched)
                    logger.debug("Using enriched entry with cloud analysis: %s", entry_id)
                except Exception as e:
                    logger.warning("Failed to load enriched entry %s: %s", entry_id, e)

            # Check if already indexed
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM entries WHERE entry_id = ?", (entry_id,))
            if cursor.fetchone():
                conn.close()
                logger.debug("Entry already indexed: %s", entry_id)
                return False
            conn.close()

            # Build searchable text
            text_parts = []

            # Try both old format and new v2 format

            # Message / Note
            if entry.get("message"):
                text_parts.append(f"Message: {entry['message']}")
            if entry.get("metadata", {}).get("note"):
                text_parts.append(f"Note: {entry['metadata']['note']}")

            # Branch (old and new format)
            branch = (entry.get("context", {}).get("git_info", {}).get("branch") or
                     entry.get("git", {}).get("branch") or
                     entry.get("metadata", {}).get("branch"))
            if branch:
                text_parts.append(f"Branch: {branch}")

            # Recent commits (v2 format)
            git = entry.get("git", {})
            recent_commits = git.get("recent_commits", [])
            if recent_commits:
                commit_msgs = []
                for c in recent_commits[:5]:
                    if isinstance(c, dict):
                        msg = c.get("message", "")
                    else:
                        msg = str(c)
                    if msg:
                        commit_msgs.append(msg[:100])
                if commit_msgs:
                    text_parts.append(f"Commits: {' | '.join(commit_msgs)}")

            # File changes (old format)
            changes = entry.get("data", {}).get("file_changes", [])
            if changes:
                changed_files = ", ".join([c.get("path", "") for c in changes[:10]])
                text_parts.append(f"Files: {changed_files}")

            # Files (v2 format) - can be dict with hotspots or list
            files = entry.get("files", {})
            if isinstance(files, dict):
                hotspots = files.get("hotspots", [])
                if hotspots:
                    # Hotspots are dicts with 'path' key
                    file_list = ", ".join([h.get("path", "") for h in hotspots[:10] if isinstance(h, dict)])
                    if file_list:
                        text_parts.append(f"Files: {file_list}")
            elif isinstance(files, list):
                file_list = ", ".join([f.get("path", f.get("name", "")) for f in files[:10] if isinstance(f, dict)])
                if file_list:
                    text_parts.append(f"Files: {file_list}")

            # Current changes (v2 format) - can be dict or list
            current_changes = git.get("current_changes", {})
            if current_changes and isinstance(current_changes, dict):
                staged = current_changes.get("staged", [])
                unstaged = current_changes.get("unstaged", [])
                all_changed = staged + unstaged
                if all_changed:
                    text_parts.append(f"Changed: {', '.join(all_changed[:10])}")

            # Todos (both formats)
            todos = entry.get("data", {}).get("todos", []) or entry.get("todos", [])
            if todos:
                todo_texts = []
                for t in todos[:5]:
                    if isinstance(t, dict):
                        todo_texts.append(t.get("text", t.get("content", ""))[:50])
                    else:
                        todo_texts.append(str(t)[:50])
                if todo_texts:
                    text_parts.append(f"TODOs: {' | '.join(todo_texts)}")

            # Cloud analysis if available (from enriched entries)
            if "cloud_analysis" in entry:
                cloud = entry["cloud_analysis"]

                # Add narrative/summary
                narrative = cloud.get("narrative", {})
                if narrative.get("technical"):
                    text_parts.append(f"Analysis: {narrative['technical']}")

                # Add risks
                risks = cloud.get("risks", [])
                if risks:
                    risk_text = " | ".join([r.get("risk", {}).get("description", "")[:80] for r in risks[:5]])
                    text_parts.append(f"Risks: {risk_text}")

                # Add recommendations
                recs = cloud.get("recommendations", [])
                if recs:
                    rec_text = " | ".join([r.get("action", "")[:80] for r in recs[:3]])
                    text_parts.append(f"Recommendations: {rec_text}")

            searchable_text = " || ".join(text_parts)

            if not searchable_text.strip():
                logger.warning("No searchable content in entry: %s", entry_id)
                return False

            # Generate embedding
            self._load_model()
            embedding = self.model.encode([searchable_text])[0]

            # Add to FAISS index
            if self.index is None:
                self._load_index()

            self.index.add(np.array([embedding], dtype=np.float32))

            # Add metadata - support both old and v2 format
            entry_timestamp = (entry.get("timestamp") or
                              entry.get("metadata", {}).get("timestamp") or
                              entry_id)  # Use entry_id as fallback
            entry_message = (entry.get("message") or
                            entry.get("metadata", {}).get("note"))
            entry_branch = (entry.get("context", {}).get("git_info", {}).get("branch") or
                           entry.get("git", {}).get("branch") or
                           entry.get("metadata", {}).get("branch"))
            entry_commit = (entry.get("context", {}).get("git_info", {}).get("commit_hash") or
                           entry.get("session_hash"))

            metadata = {
                "entry_id": entry_id,
                "timestamp": entry_timestamp,
                "message": entry_message,
                "branch": entry_branch,
                "commit_hash": entry_commit,
                "files_changed": len(changes),
                "file_path": str(entry_file),
                "searchable_text": searchable_text[:500],  # Store preview
            }
            self.metadata.append(metadata)

            # Save to database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO entries (entry_id, timestamp, message, branch, commit_hash, files_changed, file_path)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                entry_id,
                metadata["timestamp"],
                metadata["message"],
                metadata["branch"],
                metadata["commit_hash"],
                metadata["files_changed"],
                metadata["file_path"],
            ))
            conn.commit()
            conn.close()

            # Save index
            self._save_index()

            logger.info("Indexed entry: %s", entry_id)
            return True

        except Exception as exc:
            logger.error("Failed to index entry %s: %s", entry_file, exc, exc_info=True)
            return False

    def index_all(self, force: bool = False) -> int:
        """Index all entries in the diary data directory.

        Args:
            force: If True, re-index all entries even if already indexed

        Returns:
            Number of entries indexed
        """
        self._init_db()

        if force:
            logger.info("Force re-indexing all entries")
            self._create_new_index()

            # Clear database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM entries")
            conn.commit()
            conn.close()
        else:
            self._load_index()

        entries_dir = self.diary_dir / "data" / "entries"
        if not entries_dir.exists():
            logger.warning("Entries directory not found: %s", entries_dir)
            return 0

        entry_files = sorted(entries_dir.glob("*.json"))
        indexed_count = 0

        for entry_file in entry_files:
            if self.index_entry(entry_file):
                indexed_count += 1

        logger.info("Indexing complete: %d new entries indexed", indexed_count)
        return indexed_count

    def get_stats(self) -> Dict[str, Any]:
        """Get indexing statistics.

        Returns:
            Dictionary with statistics
        """
        if not self.db_path.exists():
            return {"total_entries": 0}

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM entries")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM entries")
        min_ts, max_ts = cursor.fetchone()

        conn.close()

        return {
            "total_entries": total,
            "earliest_entry": min_ts,
            "latest_entry": max_ts,
            "index_path": str(self.index_path),
            "db_path": str(self.db_path),
        }
