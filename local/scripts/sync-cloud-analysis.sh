#!/bin/bash
# DiaryMCP - Sincroniza análises cloud com índice local
# Pode ser chamado: manualmente, por cron, ou automaticamente

set -euo pipefail

DIARY_DIR="${DIARY_DIR:-.diary}"
CLOUD_URL="${DIARY_API_URL:-http://localhost:8000}"
MIN_AGE_MINUTES="${MIN_AGE_MINUTES:-5}"  # Só sincroniza análises com 5+ min

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔄 Sincronizando análises cloud...${NC}"

# Verifica se cloud está acessível
if ! curl -sf "$CLOUD_URL/health" > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Cloud não acessível, pulando sincronização${NC}"
    exit 0
fi

# Contadores
SYNCED=0
SKIPPED=0
ERRORS=0

# Tempo mínimo (só análises antigas)
MIN_TIMESTAMP=$(date -u -d "${MIN_AGE_MINUTES} minutes ago" +%s)

# Para cada entrada local
for entry_file in "$DIARY_DIR"/data/entries/*.json; do
    [ -e "$entry_file" ] || continue

    entry_id=$(basename "$entry_file" .json)

    # Verificar idade da entrada
    entry_timestamp=$(date -d "$(echo $entry_id | cut -d'T' -f1)" +%s 2>/dev/null || echo "0")

    if [ $entry_timestamp -gt $MIN_TIMESTAMP ]; then
        ((SKIPPED++))
        continue  # Muito recente, análise pode não estar pronta
    fi

    # Verificar se já foi enriquecida
    enriched_file="$DIARY_DIR/cache/enriched_${entry_id}.json"
    if [ -f "$enriched_file" ]; then
        # Já sincronizado, pular
        ((SKIPPED++))
        continue
    fi

    # Pegar session_hash
    session_hash=$(jq -r '.session_hash // empty' "$entry_file" 2>/dev/null)

    if [ -z "$session_hash" ]; then
        ((SKIPPED++))
        continue
    fi

    # Buscar análises no cloud
    cloud_response=$(curl -sf "$CLOUD_URL/sessions/$session_hash" 2>/dev/null || echo "{}")

    # Verificar se há consenso
    if echo "$cloud_response" | jq -e '.consensus_result' > /dev/null 2>&1; then
        # Extrair consenso
        consensus=$(echo "$cloud_response" | jq -r '.consensus_result')

        # Mesclar com entrada original
        jq --argjson consensus "$consensus" \
           '. + {cloud_analysis: $consensus}' \
           "$entry_file" > "$enriched_file"

        echo -e "${GREEN}✓${NC} $entry_id"
        ((SYNCED++))
    else
        ((SKIPPED++))
    fi

    # Rate limiting (não sobrecarregar cloud)
    sleep 0.1
done

echo ""
echo -e "${BLUE}📊 Resultado:${NC}"
echo "  • Sincronizadas: $SYNCED"
echo "  • Puladas: $SKIPPED"
echo "  • Erros: $ERRORS"

# Re-indexar se sincronizou algo novo
if [ $SYNCED -gt 0 ]; then
    echo ""
    echo -e "${BLUE}🔍 Re-indexando com análises enriquecidas...${NC}"

    # Indexer precisa saber usar enriched files
    "$DIARY_DIR/search.sh" --reindex 2>&1 | tail -5

    echo -e "${GREEN}✅ Índice atualizado com $SYNCED análises cloud!${NC}"
else
    echo -e "${YELLOW}ℹ️  Nada novo para sincronizar${NC}"
fi
