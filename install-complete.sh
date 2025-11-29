#!/bin/bash
# DiaryMCP - Instalação Completa Automática
# Este script instala tudo e configura suas API keys de uma vez

set -euo pipefail

# ============================================
# 🔑 CONFIGURE SUAS API KEYS AQUI (opcional)
# ============================================
# Deixe vazio para ser perguntado durante instalação
OPENAI_KEY="${OPENAI_API_KEY:-}"
OPENROUTER_KEY="${OPENROUTER_API_KEY:-}"
PROVIDER="${LLM_PROVIDER:-openai}"  # openai ou openrouter
MODEL="${LLM_MODEL:-gpt-5-mini}"

# ============================================
# Cores para output
# ============================================
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   DiaryMCP - Instalação Automática    ║${NC}"
echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo ""

# ============================================
# 1. Verificar Python
# ============================================
echo -e "${YELLOW}[1/6]${NC} Verificando Python..."

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 não encontrado!${NC}"
    echo "   Instale Python 3.11+ e tente novamente."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo -e "${GREEN}✓${NC} Python $PYTHON_VERSION encontrado"

# ============================================
# 2. Instalar dependências
# ============================================
echo ""
echo -e "${YELLOW}[2/6]${NC} Instalando dependências..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -f "$SCRIPT_DIR/requirements.txt" ]; then
    # Detectar pip ou usar python3 -m pip
    # Adicionar --break-system-packages para Python 3.11+ em Debian/Ubuntu
    PIP_FLAGS=""
    if python3 -c 'import sys; exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
        PIP_FLAGS="$PIP_FLAGS --break-system-packages"
    fi

    echo -e "   ${GRAY}Instalando pacotes Python...${NC}"

    # Mostrar progresso em tempo real
    if command -v pip &> /dev/null; then
        pip install $PIP_FLAGS -r "$SCRIPT_DIR/requirements.txt" 2>&1 | \
            grep -E "Collecting|Installing|Successfully|Requirement already" | \
            sed 's/^/   /'
    elif command -v pip3 &> /dev/null; then
        pip3 install $PIP_FLAGS -r "$SCRIPT_DIR/requirements.txt" 2>&1 | \
            grep -E "Collecting|Installing|Successfully|Requirement already" | \
            sed 's/^/   /'
    else
        python3 -m pip install $PIP_FLAGS -r "$SCRIPT_DIR/requirements.txt" 2>&1 | \
            grep -E "Collecting|Installing|Successfully|Requirement already" | \
            sed 's/^/   /'
    fi

    echo -e "${GREEN}✓${NC} Dependências instaladas"
else
    echo -e "${RED}❌ requirements.txt não encontrado em $SCRIPT_DIR${NC}"
    exit 1
fi

# ============================================
# 3. Detectar projeto
# ============================================
echo ""
echo -e "${YELLOW}[3/6]${NC} Detectando projeto..."

# Se não está em um repo git, perguntar
if [ ! -d ".git" ]; then
    echo -e "${YELLOW}⚠${NC}  Este diretório não é um repositório Git."
    read -p "   Deseja instalar aqui mesmo? [s/N] " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Ss]$ ]]; then
        echo -e "${RED}❌ Instalação cancelada${NC}"
        echo "   Navegue até o diretório do seu projeto e execute novamente."
        exit 1
    fi
fi

PROJECT_DIR="$(pwd)"
echo -e "${GREEN}✓${NC} Projeto: $PROJECT_DIR"

# ============================================
# 4. Executar install.sh
# ============================================
echo ""
echo -e "${YELLOW}[4/6]${NC} Instalando DiaryMCP no projeto..."

if [ -f "$SCRIPT_DIR/local/install.sh" ]; then
    bash "$SCRIPT_DIR/local/install.sh"
    echo -e "${GREEN}✓${NC} DiaryMCP instalado"
else
    echo -e "${RED}❌ local/install.sh não encontrado${NC}"
    exit 1
fi

# ============================================
# 5. Configurar API Keys
# ============================================
echo ""
echo -e "${YELLOW}[5/6]${NC} Configurando API Keys..."

# Perguntar por keys se não foram definidas
if [ -z "$OPENAI_KEY" ] && [ -z "$OPENROUTER_KEY" ]; then
    echo ""
    echo "Escolha seu provedor de LLM:"
    echo "  1) OpenAI (recomendado - gpt-5-mini)"
    echo "  2) OpenRouter (acesso a múltiplos modelos)"
    echo "  3) Pular (configurar depois)"
    echo ""
    read -p "Opção [1-3]: " -n 1 -r PROVIDER_CHOICE
    echo ""

    case $PROVIDER_CHOICE in
        1)
            PROVIDER="openai"
            echo ""
            echo "Obtenha sua chave em: https://platform.openai.com/api-keys"
            read -p "Cole sua OpenAI API key (sk-proj-...): " OPENAI_KEY
            ;;
        2)
            PROVIDER="openrouter"
            echo ""
            echo "Obtenha sua chave em: https://openrouter.ai/keys"
            read -p "Cole sua OpenRouter API key (sk-or-v1-...): " OPENROUTER_KEY
            read -p "Modelo desejado [openai/gpt-5-mini]: " MODEL
            MODEL=${MODEL:-openai/gpt-5-mini}
            ;;
        3)
            echo -e "${YELLOW}⚠${NC}  Pulando configuração de LLM"
            echo "   Você pode configurar depois em: .diary/config/credentials.yaml"
            SKIP_LLM=true
            ;;
        *)
            echo -e "${RED}❌ Opção inválida${NC}"
            exit 1
            ;;
    esac
fi

# Criar credentials.yaml se temos keys
if [ "${SKIP_LLM:-false}" != "true" ]; then
    CREDS_FILE=".diary/config/credentials.yaml"

    if [ -f "$CREDS_FILE" ]; then
        echo -e "${YELLOW}⚠${NC}  $CREDS_FILE já existe, criando backup..."
        cp "$CREDS_FILE" "$CREDS_FILE.backup"
    fi

    # Criar arquivo de credenciais
    cat > "$CREDS_FILE" << EOF
# DiaryMCP Credentials
# Gerado automaticamente em $(date)

llm:
  provider: '$PROVIDER'
  model: '$MODEL'

  # API Keys
  openai_api_key: ${OPENAI_KEY:+'$OPENAI_KEY'}
  openrouter_api_key: ${OPENROUTER_KEY:+'$OPENROUTER_KEY'}

  # Parâmetros
  temperature: 0.7
  max_tokens: 1500

  # GPT-5 específico
  verbosity: 'medium'       # low, medium, high
  reasoning_level: 'low'    # minimal, low, medium, high

cloud:
  api_url: null
  api_key: null
  signing_key: null

telegram:
  bot_token: null
EOF

    echo -e "${GREEN}✓${NC} API keys configuradas em $CREDS_FILE"

    # Adicionar ao .gitignore se não estiver
    if [ -f ".gitignore" ]; then
        if ! grep -q "credentials.yaml" ".gitignore"; then
            echo "" >> .gitignore
            echo "# DiaryMCP credentials" >> .gitignore
            echo ".diary/config/credentials.yaml" >> .gitignore
            echo -e "${GREEN}✓${NC} credentials.yaml adicionado ao .gitignore"
        fi
    fi
else
    echo -e "${YELLOW}⚠${NC}  LLM não configurado (modo heurísticas básicas)"
fi

# ============================================
# 6. Testar instalação
# ============================================
echo ""
echo -e "${YELLOW}[6/6]${NC} Testando instalação..."

# Verificar arquivos essenciais
CHECKS_PASSED=true

if [ ! -f ".diary/capture.sh" ]; then
    echo -e "${RED}✗${NC} .diary/capture.sh não encontrado"
    CHECKS_PASSED=false
else
    echo -e "${GREEN}✓${NC} capture.sh OK"
fi

if [ ! -f ".diary/search.sh" ]; then
    echo -e "${RED}✗${NC} .diary/search.sh não encontrado"
    CHECKS_PASSED=false
else
    echo -e "${GREEN}✓${NC} search.sh OK"
fi

if [ ! -f ".git/hooks/post-commit" ]; then
    echo -e "${YELLOW}⚠${NC}  Git hook post-commit não encontrado (normal se não é repo git)"
else
    echo -e "${GREEN}✓${NC} Git hooks instalados"
fi

# ============================================
# Finalizar
# ============================================
echo ""
echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     ✅ Instalação Concluída!           ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════╝${NC}"
echo ""

if [ "$CHECKS_PASSED" = true ]; then
    echo -e "${BLUE}🎉 DiaryMCP está pronto para uso!${NC}"
else
    echo -e "${YELLOW}⚠️  Instalação concluída com avisos${NC}"
fi

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}📖 Próximos Passos${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "1️⃣  Fazer um commit de teste:"
echo "   ${GREEN}git add .${NC}"
echo "   ${GREEN}git commit -m \"Install DiaryMCP\"${NC}"
echo "   ${YELLOW}→ Auto-captura será disparada automaticamente!${NC}"
echo ""
echo "2️⃣  Verificar capturas:"
echo "   ${GREEN}ls -lt .diary/data/entries/ | head -5${NC}"
echo ""
echo "3️⃣  Indexar para busca semântica:"
echo "   ${GREEN}.diary/search.sh --index${NC}"
echo ""
echo "4️⃣  Buscar por conceito:"
echo "   ${GREEN}.diary/search.sh \"authentication bug\"${NC}"
echo ""
echo "5️⃣  (Opcional) Iniciar daemon de monitoramento:"
echo "   ${GREEN}.diary/daemon.sh start${NC}"
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}📚 Documentação${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "• README: ${GREEN}cat $SCRIPT_DIR/README.md${NC}"
echo "• Configuração: ${GREEN}.diary/config/credentials.yaml${NC}"
echo "• Logs: ${GREEN}.diary/logs/${NC}"
echo ""

if [ "${SKIP_LLM:-false}" = "true" ]; then
    echo -e "${YELLOW}⚠️  Lembre-se de configurar sua API key:${NC}"
    echo "   ${GREEN}nano .diary/config/credentials.yaml${NC}"
    echo ""
fi

echo -e "${GREEN}✨ Divirta-se com o DiaryMCP!${NC}"
echo ""
