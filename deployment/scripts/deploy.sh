#!/usr/bin/env bash
set -euo pipefail
COMPOSE_FILE=${COMPOSE_FILE:-cloud/docker-compose.yaml}

echo "🚀 Iniciando deploy com $COMPOSE_FILE"
docker compose -f "$COMPOSE_FILE" up -d --build
echo "✅ Deploy concluído"
