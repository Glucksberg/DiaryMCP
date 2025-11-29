"""Auto-capture daemon for DiaryMCP."""

from .watcher import DiaryWatcher, start_daemon, stop_daemon

__all__ = ["DiaryWatcher", "start_daemon", "stop_daemon"]
