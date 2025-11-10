#!/usr/bin/env bash
set -euo pipefail

NOTE=${1:-}
ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)

PYBIN=${DIARY_PYTHON:-python3}

if [[ -n "$NOTE" ]]; then
  "$PYBIN" -m local.agent.cli capture "$NOTE" --project-root "$ROOT"
else
  "$PYBIN" -m local.agent.cli capture --project-root "$ROOT"
fi
