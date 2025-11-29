#!/bin/bash
# ===========================================================================
#
#    ____  _                  __  __  ____ ____    ____  ____   ____
#   |  _ \(_) __ _ _ __ _   _|  \/  |/ ___|  _ \  |  _ \|  _ \ / ___|
#   | | | | |/ _` | '__| | | | |\/| | |   | |_) | | |_) | |_) | |  _
#   | |_| | | (_| | |  | |_| | |  | | |___|  __/  |  _ <|  __/| |_| |
#   |____/|_|\__,_|_|   \__, |_|  |_|\____|_|     |_| \_\_|    \____|
#                       |___/
#
#                A JORNADA DO DESENVOLVEDOR CONSCIENTE
#
#   Script de inicializacao do Bot Telegram RPG
#
# ===========================================================================

set -e

# Detectar diretorio raiz do DiaryMCP
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIARYMCP_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo ""
echo "==========================================================================="
echo "  DiaryMCP RPG Bot - Iniciando..."
echo "==========================================================================="
echo ""

# Verificar se python-telegram-bot esta instalado
echo "[1/3] Verificando dependencias..."
if ! python3 -c "import telegram" 2>/dev/null; then
    echo "      Instalando python-telegram-bot..."
    pip install 'python-telegram-bot>=20' --quiet --break-system-packages 2>/dev/null || \
    pip install 'python-telegram-bot>=20' --quiet
    echo "      Instalado!"
else
    echo "      python-telegram-bot OK"
fi

# Verificar se PyYAML esta instalado
if ! python3 -c "import yaml" 2>/dev/null; then
    echo "      Instalando PyYAML..."
    pip install pyyaml --quiet --break-system-packages 2>/dev/null || \
    pip install pyyaml --quiet
    echo "      Instalado!"
else
    echo "      pyyaml OK"
fi

# Verificar se requests esta instalado
if ! python3 -c "import requests" 2>/dev/null; then
    echo "      Instalando requests..."
    pip install requests --quiet --break-system-packages 2>/dev/null || \
    pip install requests --quiet
    echo "      Instalado!"
else
    echo "      requests OK"
fi

echo ""

# Verificar token
echo "[2/3] Verificando configuracao..."
CREDENTIALS_FILE="$DIARYMCP_ROOT/.diary/config/credentials.yaml"

if [ ! -f "$CREDENTIALS_FILE" ]; then
    echo ""
    echo "ERRO: Arquivo de credenciais nao encontrado!"
    echo ""
    echo "Crie o arquivo: $CREDENTIALS_FILE"
    echo "Com o conteudo:"
    echo ""
    echo "  telegram:"
    echo "    bot_token: 'SEU_TOKEN_AQUI'"
    echo ""
    exit 1
fi

# Verificar se token esta configurado
TOKEN=$(python3 -c "
import yaml
with open('$CREDENTIALS_FILE') as f:
    config = yaml.safe_load(f)
token = config.get('telegram', {}).get('bot_token')
print(token if token else '')
" 2>/dev/null)

if [ -z "$TOKEN" ] || [ "$TOKEN" = "null" ] || [ "$TOKEN" = "None" ]; then
    echo ""
    echo "ERRO: bot_token nao configurado!"
    echo ""
    echo "Edite: $CREDENTIALS_FILE"
    echo ""
    echo "E adicione seu token na secao telegram:"
    echo ""
    echo "  telegram:"
    echo "    bot_token: 'SEU_TOKEN_AQUI'"
    echo ""
    echo "Obtenha o token com @BotFather no Telegram"
    echo ""
    exit 1
fi

echo "      Token configurado OK"
echo ""

# Configurar PYTHONPATH
export PYTHONPATH="$DIARYMCP_ROOT:$DIARYMCP_ROOT/cloud:$DIARYMCP_ROOT/cloud/telegram:$PYTHONPATH"

# Ir para diretorio do bot
cd "$DIARYMCP_ROOT/cloud/telegram"

# Iniciar bot
echo "[3/3] Iniciando bot..."
echo ""
echo "==========================================================================="
echo ""

python3 rpg_bot.py
