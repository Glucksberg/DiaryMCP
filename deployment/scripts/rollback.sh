#!/usr/bin/env bash
set -euo pipefail
COMPOSE_FILE=${COMPOSE_FILE:-cloud/docker-compose.yaml}

echo "⏪ Revertendo deploy com $COMPOSE_FILE"
docker compose -f "$COMPOSE_FILE" down
echo "✅ Rollback concluído"
