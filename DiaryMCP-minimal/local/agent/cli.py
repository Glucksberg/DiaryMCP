"""Command line interface for DiaryMCP local agent."""

from __future__ import annotations

import argparse
import base64
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

from shared.utils import json_dumps, ensure_directory
from shared.utils.logging import get_logger

from . import ContextCollector, DataAnonymizer, LocalCache
from .uploader import CloudUploader

logger = get_logger(__name__)


def load_credentials(project_root: Path) -> Dict[str, Any]:
    credentials_path = project_root / ".diary" / "config" / "credentials.yaml"
    if not credentials_path.exists():
        raise FileNotFoundError(
            f"Credenciais não encontradas em {credentials_path}. "
            "Crie o arquivo a partir de local/config/credentials.example.yaml"
        )
    with credentials_path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def build_uploader(project_root: Path, creds: Dict[str, Any]) -> CloudUploader:
    cloud_cfg = creds.get("cloud", {})
    signing_key = cloud_cfg.get("signing_key")
    signing_secret = None
    if signing_key:
        try:
            signing_secret = base64.urlsafe_b64decode(signing_key)
        except (ValueError, TypeError) as exc:
            raise ValueError("Chave de assinatura inválida (base64 esperado)") from exc
    return CloudUploader(
        api_url=cloud_cfg.get("api_url", "http://localhost:8000"),
        api_key=cloud_cfg.get("api_key"),
        signing_secret=signing_secret,
    )


def _save_entry_locally(project_root: Path, context: Dict[str, Any]) -> Optional[Path]:
    """Save entry to local data directory for search indexing.

    Args:
        project_root: Project root directory
        context: Captured context data

    Returns:
        Path to saved entry file, or None if failed
    """
    try:
        entries_dir = ensure_directory(project_root / ".diary" / "data" / "entries")

        # Generate timestamped filename
        timestamp = context.get("timestamp") or datetime.utcnow().isoformat()
        # Clean timestamp for filename (remove colons and microseconds)
        clean_ts = timestamp.replace(":", "-").split(".")[0]
        entry_file = entries_dir / f"{clean_ts}.json"

        # Avoid overwriting if file exists (add counter)
        counter = 1
        while entry_file.exists():
            entry_file = entries_dir / f"{clean_ts}_{counter}.json"
            counter += 1

        # Save entry
        entry_file.write_text(json.dumps(context, indent=2, sort_keys=True), encoding="utf-8")
        logger.info("Entry saved locally: %s", entry_file.name)
        return entry_file

    except Exception as exc:
        logger.warning("Failed to save entry locally: %s", exc)
        return None


def _auto_index_entry(project_root: Path, entry_file: Path) -> None:
    """Auto-index entry for semantic search (non-blocking).

    Args:
        project_root: Project root directory
        entry_file: Path to entry file
    """
    try:
        # Import here to avoid dependency issues if not installed
        from local.search.indexer import EntryIndexer, SEARCH_AVAILABLE

        if not SEARCH_AVAILABLE:
            logger.debug("Search dependencies not available, skipping auto-indexing")
            return

        indexer = EntryIndexer(project_root / ".diary")
        if indexer.index_entry(entry_file):
            logger.info("Entry auto-indexed: %s", entry_file.name)
        else:
            logger.debug("Entry already indexed or skipped: %s", entry_file.name)

    except ImportError:
        logger.debug("Search module not available, skipping auto-indexing")
    except Exception as exc:
        logger.warning("Auto-indexing failed (non-fatal): %s", exc)


def run_capture(args: argparse.Namespace) -> int:
    project_root = Path(args.project_root).resolve()
    manifest = project_root / ".diary" / "config" / "manifest.yaml"
    if not manifest.exists():
        print("Manifesto não encontrado. Execute local/install.sh primeiro.", file=sys.stderr)
        return 1

    collector = ContextCollector(project_root, config_path=manifest)
    raw_context = collector.collect_full_context()
    if args.note:
        raw_context.setdefault("metadata", {})["note"] = args.note

    anonymizer = DataAnonymizer(manifest)
    safe_context = anonymizer.anonymize(raw_context)

    cache = LocalCache(project_root)
    cache.write_json("last_capture_raw.json", raw_context)
    cache.write_json("last_capture.json", safe_context)

    # Save entry locally for search indexing
    entry_path = _save_entry_locally(project_root, raw_context)
    if entry_path:
        print(f"📝 Entrada salva: {entry_path.name}")
        # Auto-index in background (don't block on errors)
        _auto_index_entry(project_root, entry_path)

    try:
        creds = load_credentials(project_root)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    uploader = build_uploader(project_root, creds)
    result = uploader.upload(safe_context)

    if result.success:
        print("✅ Captura enviada com sucesso!")
        if result.response:
            print(json_dumps(result.response))
        return 0

    print("❌ Falha ao enviar captura:", result.error or result.status_code, file=sys.stderr)
    return 3


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DiaryMCP local agent CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    capture = sub.add_parser("capture", help="Realiza captura local e envia ao orquestrador")
    capture.add_argument("note", nargs="?", help="Nota opcional para a sessão")
    capture.add_argument("--project-root", default=".", help="Diretório do projeto")
    capture.set_defaults(func=run_capture)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover - CLI entrypoint
    raise SystemExit(main())
