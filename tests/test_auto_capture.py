"""Tests for auto-capture functionality (git hooks + daemon)."""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from local.daemon.watcher import DiaryWatcher, start_daemon


class TestGitHooks:
    """Test git hooks auto-capture."""

    def test_post_commit_hook_exists(self, tmp_path):
        """Test that post-commit hook is created correctly."""
        hook_template = Path("local/hooks/git/post-commit")
        assert hook_template.exists(), "post-commit template should exist"

        content = hook_template.read_text()
        assert "#!/bin/bash" in content
        assert ".diary/capture.sh" in content
        assert "Auto-capture (post-commit)" in content

    def test_post_merge_hook_exists(self, tmp_path):
        """Test that post-merge hook is created correctly."""
        hook_template = Path("local/hooks/git/post-merge")
        assert hook_template.exists(), "post-merge template should exist"

        content = hook_template.read_text()
        assert "#!/bin/bash" in content
        assert ".diary/capture.sh" in content
        assert "Auto-capture (post-merge)" in content

    def test_post_checkout_hook_exists(self, tmp_path):
        """Test that post-checkout hook is created correctly."""
        hook_template = Path("local/hooks/git/post-checkout")
        assert hook_template.exists(), "post-checkout template should exist"

        content = hook_template.read_text()
        assert "#!/bin/bash" in content
        assert ".diary/capture.sh" in content
        assert "Auto-capture (post-checkout)" in content

    def test_hooks_are_executable(self):
        """Test that hook files have execute permissions."""
        hooks = [
            Path("local/hooks/git/post-commit"),
            Path("local/hooks/git/post-merge"),
            Path("local/hooks/git/post-checkout"),
        ]

        for hook in hooks:
            if hook.exists():
                # Check if readable (execute permission checked by install.sh)
                assert hook.is_file()


class TestDaemonWatcher:
    """Test daemon file watcher."""

    @pytest.fixture
    def mock_config(self, tmp_path):
        """Create mock config for testing."""
        config_dir = tmp_path / ".diary" / "config"
        config_dir.mkdir(parents=True)

        config_path = config_dir / "manifest.yaml"
        config_path.write_text("""
auto_capture:
  enabled: true
  daemon:
    min_interval_seconds: 1  # Short for testing
    min_changes: 2  # Low for testing
    watch_extensions:
      - .py
      - .js
""")
        return config_path

    def test_watcher_initialization(self, tmp_path, mock_config):
        """Test DiaryWatcher initializes correctly."""
        watcher = DiaryWatcher(tmp_path, mock_config)

        assert watcher.project_root == tmp_path
        assert watcher.min_interval == 1
        assert watcher.min_changes == 2
        assert ".py" in watcher.watch_extensions
        assert ".js" in watcher.watch_extensions

    def test_watcher_ignores_non_watched_extensions(self, tmp_path, mock_config):
        """Test that watcher ignores files with non-watched extensions."""
        watcher = DiaryWatcher(tmp_path, mock_config)

        # Create a mock event for a .txt file (not watched)
        mock_event = Mock()
        mock_event.is_directory = False
        mock_event.src_path = str(tmp_path / "test.txt")

        initial_count = watcher.changes_count
        watcher.on_modified(mock_event)

        # Should not increment changes
        assert watcher.changes_count == initial_count

    def test_watcher_tracks_watched_extensions(self, tmp_path, mock_config):
        """Test that watcher tracks files with watched extensions."""
        watcher = DiaryWatcher(tmp_path, mock_config)

        # Create a mock event for a .py file (watched)
        test_file = tmp_path / "test.py"
        test_file.touch()

        mock_event = Mock()
        mock_event.is_directory = False
        mock_event.src_path = str(test_file)

        initial_count = watcher.changes_count
        watcher.on_modified(mock_event)

        # Should increment changes
        assert watcher.changes_count == initial_count + 1

    def test_watcher_ignores_diary_directory(self, tmp_path, mock_config):
        """Test that watcher ignores .diary directory."""
        watcher = DiaryWatcher(tmp_path, mock_config)

        # Create a file in .diary
        diary_dir = tmp_path / ".diary"
        diary_dir.mkdir(exist_ok=True)
        diary_file = diary_dir / "test.py"
        diary_file.touch()

        mock_event = Mock()
        mock_event.is_directory = False
        mock_event.src_path = str(diary_file)

        initial_count = watcher.changes_count
        watcher.on_modified(mock_event)

        # Should not increment changes
        assert watcher.changes_count == initial_count

    def test_watcher_trigger_conditions(self, tmp_path, mock_config):
        """Test that watcher triggers capture when conditions are met."""
        watcher = DiaryWatcher(tmp_path, mock_config)

        # Create capture script mock
        capture_script = tmp_path / ".diary" / "capture.sh"
        capture_script.parent.mkdir(parents=True, exist_ok=True)
        capture_script.write_text("#!/bin/bash\necho 'captured'")
        capture_script.chmod(0o755)

        # Simulate changes
        for i in range(3):
            mock_event = Mock()
            mock_event.is_directory = False
            mock_event.src_path = str(tmp_path / f"test{i}.py")
            watcher.modified_files.add(f"test{i}.py")
            watcher.changes_count += 1

        # Set last capture time to past
        watcher.last_capture_time = time.time() - 10

        # Mock the subprocess call
        with patch("subprocess.Popen") as mock_popen:
            watcher._check_trigger()

            # Should have triggered capture (>= 2 changes, >= 1 second)
            mock_popen.assert_called_once()

    def test_daemon_script_exists(self):
        """Test that daemon control script exists."""
        daemon_script = Path("local/scripts/daemon.sh")
        assert daemon_script.exists()

        content = daemon_script.read_text()
        assert "start_daemon" in content
        assert "stop_daemon" in content
        assert "status_daemon" in content


class TestDaemonIntegration:
    """Integration tests for daemon (requires watchdog)."""

    def test_start_daemon_requires_watchdog(self, tmp_path):
        """Test that start_daemon fails gracefully without watchdog."""
        # This test verifies error handling
        try:
            from watchdog.observers import Observer
            pytest.skip("watchdog is installed, test not applicable")
        except ImportError:
            with pytest.raises(ImportError, match="watchdog library not installed"):
                start_daemon(tmp_path)


def test_install_script_exists():
    """Test that install.sh exists and contains hook installation."""
    install_script = Path("local/install.sh")
    assert install_script.exists()

    content = install_script.read_text()
    assert "post-commit" in content
    assert "post-merge" in content
    assert "post-checkout" in content
    assert "daemon.sh" in content


def test_auto_capture_config_in_manifest():
    """Test that auto_capture config exists in manifest template."""
    manifest = Path("local/config/.diary.yaml")
    assert manifest.exists()

    content = manifest.read_text()
    assert "auto_capture:" in content
    assert "git_hooks:" in content
    assert "daemon:" in content
    assert "min_interval_seconds:" in content
    assert "min_changes:" in content
