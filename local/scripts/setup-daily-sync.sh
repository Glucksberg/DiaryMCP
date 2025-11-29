#!/bin/bash
# DiaryMCP - Configurar sincronização diária via cron

PROJECT_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
SYNC_SCRIPT="$PROJECT_ROOT/.diary/scripts/sync-cloud-analysis.sh"

echo "📅 Configurando sincronização diária..."

# Criar entrada de cron
CRON_COMMAND="0 2 * * * cd $PROJECT_ROOT && $SYNC_SCRIPT >> $PROJECT_ROOT/.diary/logs/daily-sync.log 2>&1"

# Verificar se já existe
if crontab -l 2>/dev/null | grep -q "sync-cloud-analysis.sh"; then
    echo "⚠️  Sincronização diária já configurada"
    exit 0
fi

# Adicionar ao crontab
(crontab -l 2>/dev/null; echo "$CRON_COMMAND") | crontab -

echo "✅ Sincronização diária configurada!"
echo "   Rodará todo dia às 2:00 AM"
echo ""
echo "Para verificar: crontab -l"
echo "Para remover: crontab -e (e deletar a linha)"
