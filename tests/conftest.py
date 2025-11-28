"""Pytest configuration and shared fixtures."""

import os
from pathlib import Path
from typing import Dict

import pytest


@pytest.fixture
def sample_session_context() -> Dict:
    """Sample session context for testing."""
    return {
        "session_hash": "abc123def456",
        "metadata": {
            "timestamp": "2025-11-28T10:00:00Z",
            "project": "test-project",
            "user": "testuser",
            "machine": "test-machine",
            "branch": "main",
            "session_duration": 300.5,
        },
        "git": {
            "branch": "main",
            "recent_commits": [
                {
                    "hash": "abc12345",
                    "message": "Add new feature",
                    "timestamp": "2025-11-28T09:00:00Z",
                    "files": 3,
                }
            ],
            "current_changes": [
                {
                    "file": "src/main.py",
                    "type": "M",
                    "lines_added": 10,
                    "lines_removed": 5,
                }
            ],
            "uncommitted_files": ["src/main.py"],
            "untracked_files": [],
            "stashes": 0,
            "merge_conflicts": [],
        },
        "files": {
            "by_extension": {
                ".py": [
                    {
                        "path": "src/main.py",
                        "size": 1024,
                        "modified": "2025-11-28T10:00:00Z",
                    }
                ]
            },
            "total_changed": 1,
            "hotspots": [],
        },
        "environment": {
            "open_files": [],
            "running_processes": [],
            "docker_containers": [],
            "terminal_history": [],
            "test_results": {"framework": None, "passed": 0, "failed": 0, "skipped": 0, "coverage": None},
        },
        "todos": [
            {
                "type": "TODO",
                "file": "src/main.py",
                "line": 42,
                "text": "Refactor this function",
                "context": "# TODO: Refactor this function",
            }
        ],
        "performance": {
            "lines_added": 10,
            "commits_today": 1,
            "active_time": 300.5,
            "focus_score": 95,
            "context_switches": 2,
        },
    }


@pytest.fixture
def sample_agent_results() -> Dict:
    """Sample agent analysis results for consensus testing."""
    return {
        "architect": {
            "analysis": {
                "decisions": [{"type": "refactor", "description": "Refactored main module"}],
                "tradeoffs": [],
                "risks": [{"type": "complexity", "severity": "medium", "description": "High complexity in module"}],
                "recommendations": [{"prioridade": "high", "acao": "Add tests", "beneficio": "Better coverage"}],
            },
            "confidence": 0.8,
        },
        "code_reviewer": {
            "analysis": {
                "facts": ["Modified 1 file", "Added 10 lines"],
                "insights": ["Code quality is good"],
                "findings": [],
                "recommendations": [{"action": "Add docstrings", "priority": "medium", "benefit": "Better docs"}],
            },
            "confidence": 0.7,
        },
        "storyteller": {
            "analysis": {
                "narrative": {
                    "technical": "Working on main branch, 1 file changed significantly.",
                    "personal": "testuser made good progress in 5 minutes of active work.",
                }
            },
            "confidence": 0.75,
        },
    }


@pytest.fixture
def temp_project_dir(tmp_path: Path) -> Path:
    """Create a temporary project directory for testing."""
    project_dir = tmp_path / "test_project"
    project_dir.mkdir()

    # Create .git directory
    (project_dir / ".git").mkdir()

    # Create some files
    src_dir = project_dir / "src"
    src_dir.mkdir()
    (src_dir / "main.py").write_text("# Main module\nprint('Hello')\n")

    return project_dir


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Set up mock environment variables."""
    monkeypatch.setenv("DIARYMCP_API_KEY", "test-api-key-123")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key-123")
    monkeypatch.setenv("DIARYMCP_REQUIRE_AUTH", "false")


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    """Clean environment variables before each test."""
    # Remove potentially conflicting env vars
    for key in ["DIARYMCP_API_KEY", "OPENAI_API_KEY", "DIARYMCP_DB_PATH"]:
        monkeypatch.delenv(key, raising=False)
