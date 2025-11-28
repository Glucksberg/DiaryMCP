"""Tests for local.agent.collector."""

import pytest
from pathlib import Path

from local.agent.collector import ContextCollector


class TestContextCollector:
    """Tests for ContextCollector."""

    def test_init_with_valid_path(self, temp_project_dir):
        """Test initialization with valid project path."""
        collector = ContextCollector(temp_project_dir)

        assert collector.project_root == temp_project_dir
        assert collector.config is not None

    def test_init_creates_cache_dir(self, temp_project_dir):
        """Test that initialization creates cache directory."""
        collector = ContextCollector(temp_project_dir)

        cache_dir = temp_project_dir / ".diary" / "cache"
        assert cache_dir.exists()
        assert cache_dir.is_dir()

    def test_collect_full_context_structure(self, temp_project_dir):
        """Test that collect_full_context returns correct structure."""
        collector = ContextCollector(temp_project_dir)

        context = collector.collect_full_context()

        # Check top-level keys
        assert "session_hash" in context
        assert "metadata" in context
        assert "git" in context
        assert "files" in context
        assert "environment" in context
        assert "todos" in context
        assert "performance" in context

    def test_collect_metadata(self, temp_project_dir):
        """Test metadata collection."""
        collector = ContextCollector(temp_project_dir)

        metadata = collector._collect_metadata()

        assert "timestamp" in metadata
        assert "project" in metadata
        assert "user" in metadata
        assert "machine" in metadata
        assert "branch" in metadata
        assert "session_duration" in metadata

        assert metadata["project"] == temp_project_dir.name
        assert isinstance(metadata["session_duration"], (int, float))

    def test_collect_git_context_without_git(self, tmp_path):
        """Test git context collection without git repo."""
        non_git_dir = tmp_path / "no_git"
        non_git_dir.mkdir()

        collector = ContextCollector(non_git_dir)
        git_context = collector._collect_git_context()

        # Should return empty/default structure
        assert "branch" in git_context
        assert "recent_commits" in git_context
        assert git_context["recent_commits"] == []

    def test_collect_file_changes(self, temp_project_dir):
        """Test file changes collection."""
        # Create a new file
        (temp_project_dir / "new_file.py").write_text("print('new')")

        collector = ContextCollector(temp_project_dir)
        files = collector._collect_file_changes()

        assert "by_extension" in files
        assert "total_changed" in files
        assert "hotspots" in files
        assert isinstance(files["total_changed"], int)

    def test_collect_todos(self, temp_project_dir):
        """Test TODO collection."""
        # Create file with TODOs
        src_file = temp_project_dir / "src" / "main.py"
        src_file.write_text("""
# TODO: Fix this bug
def main():
    # FIXME: Optimize this
    pass
""")

        collector = ContextCollector(temp_project_dir)
        todos = collector._collect_todos()

        # Should find at least 2 TODOs
        assert len(todos) >= 2
        assert any(t["type"] == "TODO" for t in todos)
        assert any(t["type"] == "FIXME" for t in todos)

        # Check structure
        for todo in todos:
            assert "type" in todo
            assert "file" in todo
            assert "line" in todo
            assert "text" in todo
            assert "context" in todo

    def test_generate_session_hash(self, temp_project_dir):
        """Test session hash generation."""
        collector = ContextCollector(temp_project_dir)

        hash1 = collector._generate_session_hash()
        hash2 = collector._generate_session_hash()

        # Should be strings
        assert isinstance(hash1, str)
        assert isinstance(hash2, str)

        # Should be hexadecimal
        assert all(c in "0123456789abcdef" for c in hash1)

        # Should be 16 characters (as per implementation)
        assert len(hash1) == 16

        # Different calls should produce different hashes (due to timestamp/uuid)
        assert hash1 != hash2

    def test_collect_performance_metrics(self, temp_project_dir):
        """Test performance metrics collection."""
        collector = ContextCollector(temp_project_dir)

        metrics = collector._collect_performance_metrics()

        assert "lines_added" in metrics
        assert "commits_today" in metrics
        assert "active_time" in metrics
        assert "focus_score" in metrics
        assert "context_switches" in metrics

        # Check types
        assert isinstance(metrics["lines_added"], int)
        assert isinstance(metrics["commits_today"], int)
        assert isinstance(metrics["active_time"], (int, float))
        assert isinstance(metrics["focus_score"], (int, float))
        assert isinstance(metrics["context_switches"], int)

        # Check ranges
        assert 0 <= metrics["focus_score"] <= 100
        assert metrics["active_time"] >= 0
