"""Context collection utilities executed on the developer machine."""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from shared.utils import ensure_directory, load_yaml, timestamp_now
from shared.utils.logging import get_logger

logger = get_logger(__name__)

try:  # Optional dependency
    import git  # type: ignore
except ImportError:  # pragma: no cover - optional
    git = None

try:
    import psutil  # type: ignore
except ImportError:  # pragma: no cover - optional
    psutil = None


TODO_PATTERNS = ["TODO", "FIXME", "HACK", "NOTE", "XXX", "OPTIMIZE"]


class ContextCollector:
    """Gather repository and environment context for a session."""

    def __init__(
        self,
        project_root: str | Path,
        config_path: Optional[str | Path] = None,
        max_recent_files: int = 400,
    ) -> None:
        self.project_root = Path(project_root).resolve()
        self.start_time = time.time()
        self.config = self._load_config(config_path)
        self.max_recent_files = max_recent_files
        self.cache_dir = ensure_directory(self.project_root / ".diary" / "cache")
        self.repo = self._init_repo()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def collect_full_context(self) -> Dict[str, Any]:
        logger.info("Collecting full context for project: %s", self.project_root.name)
        environment = self._collect_environment()
        todos = self._collect_todos()
        logger.debug("Collected %d TODOs", len(todos))

        context = {
            "session_hash": self._generate_session_hash(),
            "metadata": self._collect_metadata(),
            "git": self._collect_git_context(),
            "files": self._collect_file_changes(),
            "environment": environment,
            "todos": todos,
            "performance": self._collect_performance_metrics(todos=todos, environment=environment),
        }
        logger.info("Context collection complete: session_hash=%s, todos=%d, files=%d", context["session_hash"], len(todos), context["files"]["total_changed"])
        return context

    # ------------------------------------------------------------------
    # Config & helpers
    # ------------------------------------------------------------------

    def _load_config(self, config_path: Optional[str | Path]) -> Dict[str, Any]:
        if config_path:
            path = Path(config_path)
        else:
            path = self.project_root / ".diary" / "config" / "manifest.yaml"

        if path.exists():
            try:
                return load_yaml(path)
            except Exception:  # pragma: no cover - config errors fall back to default
                return {}
        return {}

    def _init_repo(self):
        if git is None:
            return None
        try:
            return git.Repo(self.project_root)
        except Exception:  # pragma: no cover - undone repository
            return None

    # ------------------------------------------------------------------
    # Metadata
    # ------------------------------------------------------------------

    def _collect_metadata(self) -> Dict[str, Any]:
        import getpass
        import platform

        duration = time.time() - self.start_time
        branch = self._get_branch_name()

        return {
            "timestamp": timestamp_now(),
            "project": self.project_root.name,
            "user": getpass.getuser(),
            "machine": platform.node(),
            "branch": branch,
            "session_duration": round(duration, 2),
        }

    def _get_branch_name(self) -> str:
        if self.repo:
            try:
                return self.repo.active_branch.name
            except TypeError:  # detached HEAD
                return "detached"
            except Exception:  # pragma: no cover
                pass
        return os.environ.get("GIT_BRANCH", "unknown")

    # ------------------------------------------------------------------
    # Git context
    # ------------------------------------------------------------------

    def _collect_git_context(self) -> Dict[str, Any]:
        if not self.repo:
            return {
                "branch": self._get_branch_name(),
                "recent_commits": [],
                "current_changes": [],
                "uncommitted_files": [],
                "untracked_files": [],
                "stashes": 0,
                "merge_conflicts": [],
            }

        repo = self.repo
        recent_commits = []
        try:
            for commit in repo.iter_commits(max_count=10):
                recent_commits.append(
                    {
                        "hash": commit.hexsha[:8],
                        "message": commit.message.strip(),
                        "timestamp": commit.committed_datetime.isoformat(),
                        "files": len(commit.stats.files),
                    }
                )
        except Exception:  # pragma: no cover - repo issues
            recent_commits = []

        current_changes = []
        try:
            diff_index = repo.index.diff(None)  # unstaged
            for diff in diff_index:
                delta = diff.diff.decode("utf-8", errors="ignore") if diff.diff else ""
                current_changes.append(
                    {
                        "file": diff.a_path,
                        "type": diff.change_type,
                        "lines_added": delta.count("\n+"),
                        "lines_removed": delta.count("\n-"),
                    }
                )
        except Exception:  # pragma: no cover
            current_changes = []

        try:
            uncommitted = [item.a_path for item in repo.index.diff(None)]
        except Exception:
            uncommitted = []

        try:
            untracked = list(repo.untracked_files)
        except Exception:
            untracked = []

        merge_conflicts = self._detect_merge_conflicts()

        try:
            stashes = len(repo.git.stash("list").splitlines())
        except Exception:
            stashes = 0

        return {
            "branch": self._get_branch_name(),
            "recent_commits": recent_commits,
            "current_changes": current_changes,
            "uncommitted_files": uncommitted,
            "untracked_files": untracked,
            "stashes": stashes,
            "merge_conflicts": merge_conflicts,
        }

    def _detect_merge_conflicts(self) -> List[str]:
        conflicts = []
        if not self.repo:
            return conflicts
        try:
            for path in self.repo.git.diff("--name-only", "--diff-filter=U").splitlines():
                if path:
                    conflicts.append(path)
        except Exception:  # pragma: no cover
            pass
        return conflicts

    # ------------------------------------------------------------------
    # Files & hotspots
    # ------------------------------------------------------------------

    def _collect_file_changes(self) -> Dict[str, Any]:
        threshold_hours = self.config.get("capture", {}).get("recent_hours", 4)
        threshold_time = datetime.now() - timedelta(hours=threshold_hours)
        changed_files: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

        include_hidden = self.config.get("capture", {}).get("include_hidden", False)
        excluded_patterns = set(self.config.get("privacy", {}).get("exclude_patterns", []))

        candidates = 0
        for path in self.project_root.rglob("*"):
            if not path.is_file():
                continue
            if not include_hidden and any(part.startswith(".") for part in path.parts):
                continue
            rel_path = str(path.relative_to(self.project_root))
            if any(Path(rel_path).match(pattern) for pattern in excluded_patterns):
                continue

            stat = path.stat()
            modified_at = datetime.fromtimestamp(stat.st_mtime)
            if modified_at < threshold_time:
                continue

            changed_files[path.suffix or "(no ext)"].append(
                {
                    "path": rel_path,
                    "size": stat.st_size,
                    "modified": modified_at.isoformat(),
                }
            )
            candidates += 1
            if candidates >= self.max_recent_files:
                break

        hotspots = self._identify_hotspots(changed_files)
        total_changed = sum(len(files) for files in changed_files.values())

        return {
            "by_extension": {k: v for k, v in changed_files.items()},
            "total_changed": total_changed,
            "hotspots": hotspots,
        }

    def _identify_hotspots(self, changed_files: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        counter: Counter[str] = Counter()
        for file_entries in changed_files.values():
            for entry in file_entries:
                counter[entry["path"]] += 1

        hotspots = []
        for path, count in counter.most_common(10):
            churn_score = round(min(1.0, count / 5.0), 2)
            hotspots.append({"path": path, "change_count": count, "churn_score": churn_score})
        return hotspots

    # ------------------------------------------------------------------
    # TODO scanning
    # ------------------------------------------------------------------

    def _collect_todos(self) -> List[Dict[str, Any]]:
        results = []
        search_dirs = self.config.get("capture", {}).get("todo_paths", ["."])
        max_results = self.config.get("capture", {}).get("max_todos", 200)
        patterns = [re.escape(pat) for pat in TODO_PATTERNS]
        regex = re.compile(rf"({'|'.join(patterns)})[:\s](.*)")

        for directory in search_dirs:
            base = (self.project_root / directory).resolve()
            if not base.exists():
                continue
            for path in base.rglob("*"):
                if not path.is_file():
                    continue
                if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".lock", ".bin"}:
                    continue
                try:
                    with path.open("r", encoding="utf-8", errors="ignore") as handle:
                        for lineno, line in enumerate(handle, start=1):
                            match = regex.search(line)
                            if match:
                                results.append(
                                    {
                                        "type": match.group(1),
                                        "file": str(path.relative_to(self.project_root)),
                                        "line": lineno,
                                        "text": match.group(2).strip(),
                                        "context": line.strip(),
                                    }
                                )
                                if len(results) >= max_results:
                                    return results
                except UnicodeDecodeError:  # pragma: no cover - skip binary file
                    continue
        return results

    # ------------------------------------------------------------------
    # Environment & metrics
    # ------------------------------------------------------------------

    def _collect_environment(self) -> Dict[str, Any]:
        open_files = self.config.get("environment", {}).get("open_files", [])
        return {
            "open_files": open_files,
            "running_processes": self._get_dev_processes(),
            "docker_containers": self._get_docker_status(),
            "terminal_history": self._get_recent_commands(),
            "test_results": self._get_test_status(),
        }

    def _get_dev_processes(self) -> List[Dict[str, Any]]:
        if not psutil:  # pragma: no cover - psutil optional
            return []

        processes = []
        keywords = self.config.get("environment", {}).get("process_keywords", ["python", "node", "docker"])
        for proc in psutil.process_iter(attrs=["pid", "name", "cmdline", "cpu_percent", "memory_info"]):
            name = proc.info.get("name") or ""
            cmdline = " ".join(proc.info.get("cmdline") or [])
            if any(keyword in cmdline for keyword in keywords):
                processes.append(
                    {
                        "pid": proc.info["pid"],
                        "name": name,
                        "command": cmdline,
                        "cpu_percent": proc.info.get("cpu_percent", 0.0),
                        "memory_mb": round((proc.info.get("memory_info").rss or 0) / (1024 * 1024), 2)
                        if proc.info.get("memory_info")
                        else 0.0,
                    }
                )
        return processes[:20]

    def _get_docker_status(self) -> List[Dict[str, Any]]:
        cmd = ["docker", "ps", "--format", "{{.ID}}::{{.Names}}::{{.Status}}"]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=2)
            if result.returncode != 0:
                return []
            containers = []
            for line in result.stdout.strip().splitlines():
                container_id, name, status = line.split("::")
                containers.append({"id": container_id, "name": name, "status": status})
            return containers
        except FileNotFoundError:  # docker não instalado
            return []
        except Exception:  # pragma: no cover - tempo excedido
            return []

    def _get_recent_commands(self) -> List[str]:
        history_file = Path.home() / ".bash_history"
        try:
            if history_file.exists():
                return history_file.read_text(encoding="utf-8", errors="ignore").splitlines()[-20:]
        except Exception:  # pragma: no cover
            pass
        return []

    def _get_test_status(self) -> Dict[str, Any]:
        cache_file = self.cache_dir / "last_test_results.json"
        if cache_file.exists():
            try:
                return json.loads(cache_file.read_text())
            except json.JSONDecodeError:
                pass
        return {
            "framework": None,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "coverage": None,
        }

    # ------------------------------------------------------------------
    # Productivity metrics
    # ------------------------------------------------------------------

    def _collect_performance_metrics(
        self,
        *,
        todos: Optional[List[Dict[str, Any]]] = None,
        environment: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        lines_added = 0
        commits_today = 0
        if self.repo:
            try:
                diff = self.repo.git.diff("--shortstat", "HEAD")
                lines_added = self._parse_lines_added(diff)
            except Exception:  # pragma: no cover
                lines_added = 0

            since = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            try:
                commits_today = sum(1 for _ in self.repo.iter_commits(since=since.isoformat()))
            except Exception:  # pragma: no cover
                commits_today = 0

        active_time = round(time.time() - self.start_time, 2)
        todos = todos or []
        environment = environment or {}
        focus_score = max(0, min(100, 100 - len(todos) // 2))
        context_switches = len(environment.get("running_processes", []))

        return {
            "lines_added": lines_added,
            "commits_today": commits_today,
            "active_time": active_time,
            "focus_score": focus_score,
            "context_switches": context_switches,
        }

    def _parse_lines_added(self, summary: str) -> int:
        match = re.search(r"(\d+)\s+insertion", summary)
        return int(match.group(1)) if match else 0

    # ------------------------------------------------------------------
    # Session hash
    # ------------------------------------------------------------------

    def _generate_session_hash(self) -> str:
        base = f"{self.project_root}-{timestamp_now()}-{uuid.uuid4()}"
        return uuid.uuid5(uuid.NAMESPACE_DNS, base).hex[:16]
