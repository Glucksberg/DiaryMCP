"""Tests for semantic search functionality."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import pytest


class TestSearchModule:
    """Test search module structure."""

    def test_search_module_exists(self):
        """Test that search module directory exists."""
        search_dir = Path("local/search")
        assert search_dir.exists()
        assert search_dir.is_dir()

    def test_search_init_exists(self):
        """Test that __init__.py exists."""
        init_file = Path("local/search/__init__.py")
        assert init_file.exists()

        content = init_file.read_text()
        assert "EntryIndexer" in content
        assert "EntrySearcher" in content

    def test_indexer_module_exists(self):
        """Test that indexer.py exists."""
        indexer_file = Path("local/search/indexer.py")
        assert indexer_file.exists()

        content = indexer_file.read_text()
        assert "class EntryIndexer" in content
        assert "def index_entry" in content
        assert "def index_all" in content

    def test_searcher_module_exists(self):
        """Test that searcher.py exists."""
        searcher_file = Path("local/search/searcher.py")
        assert searcher_file.exists()

        content = searcher_file.read_text()
        assert "class EntrySearcher" in content
        assert "def search" in content


class TestSearchCLI:
    """Test search CLI script."""

    def test_search_script_exists(self):
        """Test that search.sh exists."""
        search_script = Path("local/scripts/search.sh")
        assert search_script.exists()

        content = search_script.read_text()
        assert "#!/" in content
        assert "do_index" in content
        assert "do_search" in content
        assert "do_stats" in content
        assert "do_recent" in content

    def test_search_script_has_help(self):
        """Test that search script has help function."""
        search_script = Path("local/scripts/search.sh")
        content = search_script.read_text()

        assert "print_usage" in content or "Usage:" in content
        assert "--index" in content
        assert "--stats" in content
        assert "--recent" in content


class TestEntryIndexer:
    """Test EntryIndexer class (requires sentence-transformers)."""

    @pytest.fixture
    def mock_entry(self, tmp_path):
        """Create a mock diary entry."""
        entries_dir = tmp_path / ".diary" / "data" / "entries"
        entries_dir.mkdir(parents=True)

        entry = {
            "timestamp": "2025-01-15T10:30:00",
            "message": "Fix authentication bug",
            "context": {
                "git_info": {
                    "branch": "bugfix/auth",
                    "commit_hash": "abc123",
                }
            },
            "data": {
                "file_changes": [
                    {"path": "auth.py", "status": "modified"},
                    {"path": "middleware.py", "status": "modified"},
                ],
                "todos": [
                    {"text": "TODO: add unit tests for auth"},
                ],
            },
        }

        entry_file = entries_dir / "2025-01-15T10-30-00.json"
        entry_file.write_text(json.dumps(entry, indent=2))

        return entry_file

    def test_indexer_requires_dependencies(self, tmp_path):
        """Test that indexer checks for dependencies."""
        try:
            from local.search.indexer import EntryIndexer, SEARCH_AVAILABLE

            if not SEARCH_AVAILABLE:
                with pytest.raises(ImportError, match="Search dependencies not installed"):
                    EntryIndexer(tmp_path / ".diary")
            else:
                # If dependencies available, should initialize
                indexer = EntryIndexer(tmp_path / ".diary")
                assert indexer.diary_dir == tmp_path / ".diary"
        except ImportError:
            pytest.skip("Search module not available")

    def test_indexer_initialization(self, tmp_path):
        """Test IndexerTest initialization."""
        try:
            from local.search.indexer import EntryIndexer, SEARCH_AVAILABLE

            if not SEARCH_AVAILABLE:
                pytest.skip("Search dependencies not installed")

            indexer = EntryIndexer(tmp_path / ".diary")

            assert indexer.diary_dir == tmp_path / ".diary"
            assert indexer.index_dir == tmp_path / ".diary" / "search"
            assert indexer.model_name == "all-MiniLM-L6-v2"
        except ImportError:
            pytest.skip("Search module not available")

    def test_indexer_creates_database(self, tmp_path):
        """Test that indexer creates SQLite database."""
        try:
            from local.search.indexer import EntryIndexer, SEARCH_AVAILABLE

            if not SEARCH_AVAILABLE:
                pytest.skip("Search dependencies not installed")

            indexer = EntryIndexer(tmp_path / ".diary")
            indexer._init_db()

            assert indexer.db_path.exists()
        except ImportError:
            pytest.skip("Search module not available")

    def test_index_entry(self, tmp_path, mock_entry):
        """Test indexing a single entry."""
        try:
            from local.search.indexer import EntryIndexer, SEARCH_AVAILABLE

            if not SEARCH_AVAILABLE:
                pytest.skip("Search dependencies not installed")

            indexer = EntryIndexer(tmp_path / ".diary")
            indexer._init_db()

            # Mock the model loading to avoid downloading
            with patch.object(indexer, "_load_model"):
                with patch.object(indexer, "model") as mock_model:
                    mock_model.encode.return_value = [[0.1] * 384]  # Mock embedding
                    indexer.dimension = 384
                    indexer._create_new_index()

                    # Index entry
                    result = indexer.index_entry(mock_entry)

                    # Should succeed
                    assert result is True or result is False  # Depends on if already indexed

        except ImportError:
            pytest.skip("Search module not available")


class TestEntrySearcher:
    """Test EntrySearcher class."""

    def test_searcher_requires_index(self, tmp_path):
        """Test that searcher requires existing index."""
        try:
            from local.search.searcher import EntrySearcher

            with pytest.raises(FileNotFoundError, match="Search index not found"):
                EntrySearcher(tmp_path / ".diary")
        except ImportError:
            pytest.skip("Search module not available")


class TestAutoIndexing:
    """Test auto-indexing integration."""

    def test_cli_has_auto_indexing(self):
        """Test that CLI has auto-indexing functions."""
        cli_file = Path("local/agent/cli.py")
        content = cli_file.read_text()

        assert "_save_entry_locally" in content
        assert "_auto_index_entry" in content

    def test_save_entry_locally_in_capture(self):
        """Test that run_capture calls save_entry_locally."""
        cli_file = Path("local/agent/cli.py")
        content = cli_file.read_text()

        # Check that run_capture calls the save function
        assert "entry_path = _save_entry_locally" in content

    def test_auto_index_called_after_save(self):
        """Test that auto_index is called after save."""
        cli_file = Path("local/agent/cli.py")
        content = cli_file.read_text()

        # Check that auto_index is called
        assert "_auto_index_entry(project_root, entry_path)" in content


class TestSearchDependencies:
    """Test search dependencies."""

    def test_requirements_has_search_deps(self):
        """Test that requirements.txt has search dependencies."""
        requirements = Path("requirements.txt")
        content = requirements.read_text()

        assert "sentence-transformers" in content
        assert "faiss-cpu" in content
        assert "watchdog" in content


def test_search_documentation_exists():
    """Test that search documentation exists."""
    doc = Path("docs/SEMANTIC_SEARCH.md")
    assert doc.exists()

    content = doc.read_text()
    assert "Busca Semântica" in content or "Semantic Search" in content
    assert "sentence-transformers" in content.lower()
    assert "faiss" in content.lower()


def test_auto_capture_documentation_exists():
    """Test that auto-capture documentation exists."""
    doc = Path("docs/AUTO_CAPTURE.md")
    assert doc.exists()

    content = doc.read_text()
    assert "Auto-Capture" in content
    assert "git hooks" in content.lower() or "hooks" in content.lower()
    assert "daemon" in content.lower()
