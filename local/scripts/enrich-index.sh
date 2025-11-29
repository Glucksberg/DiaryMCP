#!/bin/bash
# Script para enriquecer índice local com análises do cloud

DIARY_DIR=".diary"
CLOUD_URL="${DIARY_API_URL:-http://localhost:8000}"

echo "🔄 Enriquecendo índice local com análises cloud..."

# Para cada entrada local
for entry_file in $DIARY_DIR/data/entries/*.json; do
    entry_id=$(basename "$entry_file" .json)

    # Pega session_hash
    session_hash=$(jq -r '.session_hash' "$entry_file")

    # Busca análises no cloud
    cloud_data=$(curl -s "$CLOUD_URL/sessions/$session_hash" 2>/dev/null)

    if [ $? -eq 0 ] && [ -n "$cloud_data" ]; then
        # Extrai análises
        consensus=$(echo "$cloud_data" | jq -r '.consensus_result // {}')

        # Cria arquivo enriched
        jq --argjson consensus "$consensus" '. + {cloud_analysis: $consensus}' \
            "$entry_file" > "$DIARY_DIR/cache/enriched_$entry_id.json"

        echo "  ✓ Enriquecido: $entry_id"
    fi
done

echo "✅ Re-indexando com dados enriquecidos..."
.diary/search.sh --reindex-enriched

echo "🎉 Índice enriquecido com análises IA!"
