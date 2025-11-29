"""File system watcher for intelligent auto-capture."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path
from typing import Set

from shared.utils import load_yaml
from shared.utils.logging import get_logger

logger = get_logger(__name__)

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler, FileModifiedEvent
except ImportError:
    Observer = None
    FileSystemEventHandler = object
    FileModifiedEvent = None
    logger.warning("watchdog not installed. File watching disabled. Install with: pip install watchdog")


class DiaryWatcher(FileSystemEventHandler if FileSystemEventHandler else object):
    """Watches filesystem for code changes and triggers auto-capture."""

    def __init__(self, project_root: str | Path, config_path: str | Path | None = None):
        self.project_root = Path(project_root).resolve()
        self.config = self._load_config(config_path)

        # State tracking
        self.last_capture_time = time.time()
        self.changes_count = 0
        self.modified_files: Set[str] = set()

        # Configuration
        daemon_config = self.config.get("auto_capture", {}).get("daemon", {})
        self.min_interval = daemon_config.get("min_interval_seconds", 300)  # 5 min default
        self.min_changes = daemon_config.get("min_changes", 10)  # 10 files default
        self.watch_extensions = set(daemon_config.get("watch_extensions", [
            ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs",
            ".c", ".cpp", ".h", ".hpp", ".cs", ".rb", ".php"
        ]))

        logger.info(
            "DiaryWatcher initialized: min_interval=%ds, min_changes=%d, extensions=%s",
            self.min_interval,
            self.min_changes,
            self.watch_extensions,
        )

    def _load_config(self, config_path: str | Path | None) -> dict:
        """Load configuration from manifest."""
        if config_path:
            path = Path(config_path)
        else:
            path = self.project_root / ".diary" / "config" / "manifest.yaml"

        if path.exists():
            try:
                return load_yaml(path)
            except Exception:
                logger.warning("Failed to load config from %s", path)
                return {}
        return {}

    def on_modified(self, event):
        """Called when a file is modified."""
        if event.is_directory:
            return

        file_path = Path(event.src_path)

        # Check if extension is in watch list
        if file_path.suffix not in self.watch_extensions:
            return

        # Ignore .diary directory
        try:
            file_path.relative_to(self.project_root / ".diary")
            return  # Inside .diary, ignore
        except ValueError:
            pass  # Not in .diary, continue

        # Track modification
        rel_path = str(file_path.relative_to(self.project_root))
        if rel_path not in self.modified_files:
            self.modified_files.add(rel_path)
            self.changes_count += 1
            logger.debug("File modified: %s (total changes: %d)", rel_path, self.changes_count)

        # Check if should trigger capture
        self._check_trigger()

    def _check_trigger(self):
        """Check if conditions are met to trigger auto-capture."""
        now = time.time()
        elapsed = now - self.last_capture_time

        # Conditions:
        # 1. Enough time passed since last capture
        # 2. Enough changes accumulated
        if elapsed >= self.min_interval and self.changes_count >= self.min_changes:
            logger.info(
                "Auto-capture triggered: %d changes in %.1f seconds",
                self.changes_count,
                elapsed
            )
            self._trigger_capture()

    def _trigger_capture(self):
        """Trigger a capture via the capture script."""
        capture_script = self.project_root / ".diary" / "capture.sh"

        if not capture_script.exists():
            logger.warning("Capture script not found: %s", capture_script)
            return

        try:
            # Build capture message
            files_summary = f"{len(self.modified_files)} files modified"
            message = f"Auto-capture (daemon): {files_summary}"

            # Run capture in background
            subprocess.Popen(
                [str(capture_script), message],
                cwd=self.project_root,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,  # Detach from parent
            )

            logger.info("Auto-capture triggered successfully")

            # Reset counters
            self.last_capture_time = time.time()
            self.changes_count = 0
            self.modified_files.clear()

        except Exception as exc:
            logger.error("Failed to trigger capture: %s", exc, exc_info=True)

    def manual_trigger(self):
        """Manually trigger a capture (ignoring interval/change limits)."""
        logger.info("Manual capture trigger requested")
        self._trigger_capture()


def start_daemon(project_root: str | Path, config_path: str | Path | None = None) -> Observer:
    """Start the auto-capture daemon.

    Args:
        project_root: Root directory of the project
        config_path: Optional path to manifest.yaml

    Returns:
        Observer instance (call .stop() to stop watching)

    Raises:
        ImportError: If watchdog is not installed
    """
    if Observer is None:
        raise ImportError(
            "watchdog library not installed. "
            "Install with: pip install watchdog"
        )

    project_root = Path(project_root).resolve()
    logger.info("Starting DiaryMCP daemon for %s", project_root)

    # Create watcher
    watcher = DiaryWatcher(project_root, config_path)

    # Create observer
    observer = Observer()
    observer.schedule(watcher, str(project_root), recursive=True)
    observer.start()

    logger.info("DiaryMCP daemon started successfully")
    return observer


def stop_daemon(observer: Observer):
    """Stop the auto-capture daemon.

    Args:
        observer: Observer instance returned by start_daemon()
    """
    logger.info("Stopping DiaryMCP daemon")
    observer.stop()
    observer.join()
    logger.info("DiaryMCP daemon stopped")
