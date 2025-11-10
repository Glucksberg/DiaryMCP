#!/usr/bin/env bash
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
TEMPLATES="$ROOT/local"
DIARY_DIR="$ROOT/.diary"

echo "📦 DiaryMCP v2 :: instalando no projeto"
echo "Projeto: $ROOT"

mkdir -p "$DIARY_DIR"/config "$DIARY_DIR"/cache "$DIARY_DIR"/data/entries "$DIARY_DIR"/scripts "$DIARY_DIR"/hooks

# Configurações ----------------------------------------------------------
if [[ ! -f "$DIARY_DIR/config/manifest.yaml" ]]; then
  cp "$TEMPLATES/config/.diary.yaml" "$DIARY_DIR/config/manifest.yaml"
  echo "✓ manifesto criado em .diary/config/manifest.yaml"
else
  echo "• manifesto já existente (mantido)"
fi

if [[ ! -f "$DIARY_DIR/.diaryprivate" ]]; then
  cp "$TEMPLATES/config/.diaryprivate" "$DIARY_DIR/.diaryprivate"
  echo "✓ regras privadas adicionadas"
fi

if [[ ! -f "$DIARY_DIR/config/credentials.yaml" ]]; then
  cp "$TEMPLATES/config/credentials.example.yaml" "$DIARY_DIR/config/credentials.yaml"
  echo "⚠️  configure credenciais em .diary/config/credentials.yaml"
fi

# Scripts ----------------------------------------------------------------
cp "$TEMPLATES/scripts/capture.sh" "$DIARY_DIR/capture.sh"
chmod +x "$DIARY_DIR/capture.sh"
echo "✓ script de captura pronto (.diary/capture.sh)"

# Hooks ------------------------------------------------------------------
cp "$TEMPLATES/hooks/git/pre-commit" "$DIARY_DIR/hooks/pre-commit"
cp "$TEMPLATES/hooks/git/post-commit" "$DIARY_DIR/hooks/post-commit"
chmod +x "$DIARY_DIR/hooks/pre-commit" "$DIARY_DIR/hooks/post-commit"

if [[ -d "$ROOT/.git" ]]; then
  cp "$TEMPLATES/hooks/git/pre-commit" "$ROOT/.git/hooks/pre-commit"
  cp "$TEMPLATES/hooks/git/post-commit" "$ROOT/.git/hooks/post-commit"
  chmod +x "$ROOT/.git/hooks/pre-commit" "$ROOT/.git/hooks/post-commit"
  echo "✓ hooks instalados em .git/hooks"
else
  echo "• repositório git não detectado (hooks não instalados)"
fi

# IDE hooks --------------------------------------------------------------
mkdir -p "$DIARY_DIR/hooks/ide"
cp "$TEMPLATES/hooks/ide/vscode-extension.js" "$DIARY_DIR/hooks/ide/vscode-extension.js"
cp "$TEMPLATES/hooks/ide/vim-plugin.vim" "$DIARY_DIR/hooks/ide/vim-plugin.vim"

echo "Instalação concluída. Próximos passos:" 
echo "1. Edite .diary/config/credentials.yaml"
echo "2. Execute .diary/capture.sh 'nota da sessão' para testar"
