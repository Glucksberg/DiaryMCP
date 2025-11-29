# DiaryMCP v2 - Quick Start

Guia rápido para começar a usar o DiaryMCP v2 com auto-capture e busca semântica.

## Instalação em 3 Passos

### 1. Clone e Instale Dependências

```bash
git clone <repo-url> DiaryMCP
cd DiaryMCP

# Instalar dependências Python
pip install -r requirements.txt

# Para desenvolvimento/testes
pip install -r requirements-dev.txt
```

### 2. Instale no Seu Projeto

```bash
# Vá para o diretório do seu projeto
cd /path/to/seu/projeto

# Execute o instalador do DiaryMCP
/path/to/DiaryMCP/local/install.sh

# Ou se DiaryMCP está no PATH:
# ./DiaryMCP/local/install.sh
```

Saída esperada:
```
📦 DiaryMCP v2 :: instalando no projeto
Projeto: /path/to/seu/projeto

✓ manifesto criado em .diary/config/manifest.yaml
✓ regras privadas adicionadas
⚠️  configure credenciais em .diary/config/credentials.yaml
✓ script de captura pronto (.diary/capture.sh)
✓ script de busca semântica pronto (.diary/search.sh)
✓ git hooks instalados (post-commit, post-merge, post-checkout)
  📸 Auto-capture será ativado após commits, merges e troca de branches
✓ daemon de auto-capture disponível (.diary/daemon.sh)

════════════════════════════════════════════════════════════════
✅ Instalação concluída!
════════════════════════════════════════════════════════════════
```

### 3. Configure Credenciais (Opcional)

Se você quiser usar o orquestrador cloud:

```bash
cd /path/to/seu/projeto

# Editar credenciais
nano .diary/config/credentials.yaml
```

Preencha:
```yaml
cloud:
  api_url: 'http://localhost:8000'  # ou URL do seu servidor
  api_key: 'sua-api-key-aqui'
  signing_key: 'sua-signing-key-base64-aqui'
```

**Nota**: Você pode usar DiaryMCP 100% localmente sem cloud!

## Uso Básico

### Captura Manual

```bash
# Captura com nota
.diary/capture.sh "implemented user authentication"

# Captura sem nota (usa git info)
.diary/capture.sh
```

### Captura Automática (Git Hooks)

Após instalação, capturas acontecem automaticamente:

```bash
git add .
git commit -m "Add login page"
# 📸 Auto-capture disparado em background!

git checkout -b feature/new-ui
# 📸 Auto-capture ao trocar de branch!

git pull origin main
# 📸 Auto-capture após merge!
```

### Busca Semântica

```bash
# Primeira vez: indexar entradas existentes
.diary/search.sh --index

# Buscar por conceito
.diary/search.sh "authentication bug"

# Buscar com filtros
.diary/search.sh --branch main "refactoring"
.diary/search.sh --top-k 3 "performance optimization"

# Ver entradas recentes
.diary/search.sh --recent 10

# Ver estatísticas
.diary/search.sh --stats
```

### Daemon de Monitoramento (Opcional)

Para capturas automáticas mesmo sem commits:

```bash
# Iniciar daemon
.diary/daemon.sh start

# Verificar status
.diary/daemon.sh status

# Parar daemon
.diary/daemon.sh stop
```

O daemon captura automaticamente após:
- 10 mudanças em arquivos de código (`.py`, `.js`, `.ts`, etc.)
- Intervalo mínimo de 5 minutos desde última captura

## Workflow Recomendado

### Para Desenvolvimento Diário

```bash
# 1. Inicie o daemon no começo do dia (opcional)
.diary/daemon.sh start

# 2. Desenvolva normalmente
# - Git hooks capturam automaticamente a cada commit
# - Daemon captura mudanças intermediárias

# 3. Ao final do dia, revise o que foi feito
.diary/search.sh --recent 20

# 4. Busque contexto sobre algo específico
.diary/search.sh "bug fix in payment module"
```

### Para Revisão de Código

```bash
# Encontrar quando você trabalhou em algo
.diary/search.sh "refactoring authentication module"

# Ver commits de uma branch específica
.diary/search.sh --branch feature/new-api "implementation"

# Revisar mudanças grandes
.diary/search.sh --min-files 5 "migration"
```

### Para Debugging

```bash
# Encontrar quando bug foi introduzido
.diary/search.sh "broke login after refactoring"

# Ver o que mudou em arquivos específicos
.diary/search.sh "modified auth.py"

# Rastrear experimentos
.diary/search.sh "testing performance improvements"
```

## Estrutura de Arquivos

Após instalação, seu projeto terá:

```
seu-projeto/
├── .diary/
│   ├── config/
│   │   ├── manifest.yaml          # Configuração do DiaryMCP
│   │   └── credentials.yaml       # API keys (gitignored)
│   ├── data/
│   │   └── entries/               # Capturas salvas localmente
│   │       ├── 2025-01-10T14-30-00.json
│   │       └── 2025-01-15T18-45-00.json
│   ├── search/
│   │   ├── faiss.index            # Índice vetorial
│   │   ├── metadata.pkl           # Metadados de busca
│   │   └── entries.db             # SQLite database
│   ├── cache/
│   │   ├── last_capture.json      # Última captura (anonimizada)
│   │   └── last_capture_raw.json  # Última captura (raw)
│   ├── logs/
│   │   └── daemon.log             # Logs do daemon
│   ├── capture.sh                 # Script de captura
│   ├── search.sh                  # Script de busca
│   └── daemon.sh                  # Controle do daemon
├── .git/
│   └── hooks/
│       ├── post-commit            # Auto-capture hook
│       ├── post-merge             # Auto-capture hook
│       └── post-checkout          # Auto-capture hook
└── .diaryprivate                  # Regras de privacidade (opcional)
```

## Configuração Avançada

### Personalizar Auto-Capture

Edite `.diary/config/manifest.yaml`:

```yaml
auto_capture:
  enabled: true

  git_hooks:
    post_commit: true      # Desabilitar se não quiser auto-capture em commits
    post_merge: true
    post_checkout: false   # Desabilitar se trocar de branch frequentemente

  daemon:
    min_interval_seconds: 600   # Aumentar intervalo (10 min)
    min_changes: 20              # Exigir mais mudanças
    watch_extensions:
      - .py
      - .js
      # Adicionar/remover extensões
```

### Personalizar Coleta de Dados

```yaml
capture:
  recent_hours: 4         # Capturar arquivos modificados nas últimas 4h
  include_hidden: false   # Ignorar arquivos/pastas ocultos
  max_todos: 200          # Número máximo de TODOs a coletar
  depth: normal           # shallow | normal | deep
```

### Privacidade

Edite `.diary/.diaryprivate` para excluir padrões:

```gitignore
# Secrets
*.env
*.pem
*.key
credentials.*

# Cache/Build
node_modules/
__pycache__/
dist/
build/

# Pessoal
notes.txt
private/
```

## Comandos Úteis

### Gestão

```bash
# Ver help de cada comando
.diary/capture.sh --help
.diary/search.sh --help
.diary/daemon.sh

# Limpar cache
rm -rf .diary/cache/*

# Re-indexar tudo (se índice corrompido)
rm -rf .diary/search/
.diary/search.sh --index
```

### Manutenção

```bash
# Ver espaço usado
du -sh .diary/

# Contar entradas
ls -1 .diary/data/entries/ | wc -l

# Ver última captura
cat .diary/cache/last_capture.json | jq .

# Exportar todas entradas
tar -czf diary-backup-$(date +%Y%m%d).tar.gz .diary/data/entries/
```

## Troubleshooting

### Git hooks não funcionam

```bash
# Verificar se hooks existem e são executáveis
ls -la .git/hooks/post-commit

# Reinstalar
/path/to/DiaryMCP/local/install.sh
```

### Busca não encontra nada

```bash
# Verificar se há entradas
ls .diary/data/entries/

# Re-indexar
.diary/search.sh --index

# Verificar índice
.diary/search.sh --stats
```

### Daemon não inicia

```bash
# Verificar dependências
python3 -c "import watchdog; print('OK')"

# Se falhar:
pip install watchdog

# Ver logs
cat .diary/logs/daemon.log
```

### Dependências de busca faltando

```bash
# Instalar manualmente
pip install sentence-transformers faiss-cpu

# Ou via requirements
pip install -r requirements.txt
```

## Próximos Passos

📖 **Documentação Detalhada**:
- [AUTO_CAPTURE.md](./AUTO_CAPTURE.md) - Guia completo de auto-capture
- [SEMANTIC_SEARCH.md](./SEMANTIC_SEARCH.md) - Guia completo de busca semântica
- [v2.md](./v2.md) - Arquitetura completa do sistema

🚀 **Features Futuras**:
- [PLANEJAMENTO_PROXIMOS_SPRINTS.md](./PLANEJAMENTO_PROXIMOS_SPRINTS.md) - Roadmap

💬 **Suporte**:
- GitHub Issues: <repo-url>/issues
- Documentação: `docs/`

## Exemplos Reais

### Exemplo 1: Tracking de Bug Fix

```bash
# Desenvolvedor encontra bug
git checkout -b bugfix/payment-error

# Trabalha no fix (auto-capture via daemon + commits)
# ... edita código ...
git commit -m "Fix payment validation"
# 📸 Auto-capture

# Semanas depois, quer revisar o fix
.diary/search.sh "payment validation bug fix"

# Resultado:
# [2025-01-15T14:30:00] Fix payment validation (similarity: 95%)
# Branch: bugfix/payment-error | Files: 3
# Preview: "Fixed payment validation logic in checkout.py..."
```

### Exemplo 2: Code Review Preparation

```bash
# Antes de criar PR, revisar o que foi feito na branch
.diary/search.sh --branch feature/new-dashboard "implemented"

# Resultados mostram todas implementações na branch
# Útil para escrever descrição do PR
```

### Exemplo 3: Onboarding de Novo Dev

```bash
# Novo dev quer entender autenticação
.diary/search.sh "authentication implementation"

# Busca retorna todas as sessões onde autenticação foi trabalhada
# Com contexto, arquivos modificados, mensagens de commit, etc.
```

---

**Pronto!** Agora você tem DiaryMCP v2 configurado com auto-capture e busca semântica. 🎉

Desenvolva normalmente e deixe o DiaryMCP capturar automaticamente seu progresso!
