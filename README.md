# DiaryMCP Federated v2

Reimplementação do DiaryMCP com arquitetura federada: orquestrador FastAPI, agentes especializados, consenso distribuído, bot Telegram e memória vetorial.

- Plano completo: `docs/v2.md`
- Este branch (`v2`) acompanha a reconstrução do zero
- Licença: `LICENSE`

## Estrutura

- `local/` – agente local (collector, anonymizer, uploader, hooks, install)
- `cloud/` – orquestrador (API, queue, dispatcher, consensus, agentes)
- `shared/` – contratos, protocolos e utilidades comuns
- `deployment/` – scripts, docker-compose, placeholders Terraform/K8s

## Requisitos

- Python 3.11+
- `pip install -r requirements.txt`
- Docker (opcional, para deploy com compose)
- Dependências extras (opcionais): `sentence-transformers`, `pinecone-client`

## Início Rápido

### 1. Orquestrador (local)

```bash
uvicorn cloud.orchestrator.api:app --reload
```

Ou via Docker Compose:

```bash
docker compose -f cloud/docker-compose.yaml up --build
```

### 2. Instalar agente local

```bash
./local/install.sh
```

Cria `.diary/` com manifest, credenciais de exemplo, hooks e scripts.

### 3. Capturar sessão

```bash
.diary/capture.sh "Implementando API de usuários"
```

Fluxo local:
1. `ContextCollector` recolhe git/arquivos/processos
2. `DataAnonymizer` aplica regras de privacidade
3. `CloudUploader` envia para `/captures`

## Componentes do Orquestrador

- `cloud/orchestrator/api.py` – FastAPI (`/health`, `/captures`, `/sessions`)
- `cloud/orchestrator/queue.py` – fila assíncrona para capturas
- `cloud/orchestrator/dispatcher.py` – aciona agentes e consenso
- `cloud/orchestrator/consensus.py` – agregação tolerante a falhas
- `cloud/agents/` – agentes `architect`, `code_reviewer`, `storyteller`, `connector`
- `cloud/storage/` – repositório SQLite (`DatabaseSessionRepository`) + fallback in-memory + cliente Pinecone com degradação local

## Bot do Telegram

```python
from cloud.telegram import DiaryMCPBot

bot = DiaryMCPBot(token="TELEGRAM_TOKEN", orchestrator_api="http://localhost:8000")
bot.run_polling()
```

- Comandos disponíveis: `/start`, `/status`, `/last`
- Requer `python-telegram-bot>=20`

## Deploy

- `cloud/Dockerfile` + `cloud/docker-compose.yaml`
- `deployment/scripts/deploy.sh` – `docker compose up -d --build`
- `deployment/scripts/rollback.sh` – `docker compose down`
- `deployment/k8s/diarymcp-deployment.yaml` – manifesto base para Kubernetes
- `deployment/terraform/` – placeholder para IaC

## Próximos Passos

- Integrar armazenamento externo (PostgreSQL/Redis) e caching de fila
- Conectar LLMs reais e completar algoritmo de consenso bizantino
- Expandir integrações (Pinecone completo, notificações, dashboards)
- Automatizar CI/CD (lint, testes, build de imagens)

Contribuições são bem-vindas via PRs direcionadas ao branch `v2`.
