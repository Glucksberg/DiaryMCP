"""Local semantic search for DiaryMCP entries."""

from .indexer import EntryIndexer
from .searcher import EntrySearcher

__all__ = ["EntryIndexer", "EntrySearcher"]
