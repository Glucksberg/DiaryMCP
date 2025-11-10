"""Command line interface for DiaryMCP local agent."""

from __future__ import annotations

import argparse
import base64
import sys
from pathlib import Path
from typing import Any, Dict

import yaml

from shared.utils import json_dumps

from . import ContextCollector, DataAnonymizer, LocalCache
from .uploader import CloudUploader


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
