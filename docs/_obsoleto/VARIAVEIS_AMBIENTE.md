# 🔧 Variáveis de Ambiente - DiaryMCP v2

## 📋 Visão Geral

O DiaryMCP v2 usa uma **abordagem híbrida** para configuração:
- **Arquivos YAML** para configurações locais e credenciais
- **Variáveis de ambiente** para configurações de runtime e deploy
- **Fallbacks inteligentes** quando valores não estão definidos

---

## 🏗️ Arquitetura de Configuração

### 1. **Configuração Local** (YAML)
Localizada em `.diary/config/`:
- `manifest.yaml` - Configurações do projeto
- `credentials.yaml` - Credenciais sensíveis (não versionado)

### 2. **Variáveis de Ambiente** (Runtime)
Usadas principalmente para:
- Deploy em containers (Docker/Kubernetes)
- Configurações de runtime do orquestrador
- Overrides de configuração

---

## 📁 ESTRUTURA DE CONFIGURAÇÃO

```
.diary/
└── config/
    ├── manifest.yaml          # Configurações do projeto
    └── credentials.yaml       # Credenciais (criado a partir de example)
```

### Arquivo: `local/config/.diary.yaml` (Template)
```yaml
project:
  name: null
  type: auto        # auto | python | node | go | other
  root: '.'

capture:
  recent_hours: 4
  include_hidden: false
  todo_paths: ['.']
  max_todos: 200
  depth: normal     # shallow | normal | deep

environment:
  process_keywords:
    - python
    - node
    - docker

privacy:
  anonymize_data: true
  exclude_patterns:
    - '*.env'
    - '*.pem'
    - '.diary/**'
    - '.git/**'

consensus:
  min_agreement: 0.66
  validation_runs: 3

cloud:
  api_url: 'http://localhost:8000'
  api_key: null
  signing_key_path: '.diary/config/signing.key'
```

### Arquivo: `local/config/credentials.example.yaml` (Template)
```yaml
openai:
  api_key: 'sk-...'

telegram:
  bot_token: null

pinecone:
  api_key: null
  environment: 'us-east-1'
  index_name: 'diarymcp'

cloud:
  api_url: 'http://localhost:8000'
  api_key: null
  signing_key: null   # Base64

team:
  id: null
  name: null
```

---

## 🔐 VARIÁVEIS DE AMBIENTE DISPONÍVEIS

### ☁️ **Cloud/Orquestrador**

#### `DIARYMCP_DB_PATH`
- **Descrição**: Caminho para o banco de dados SQLite
- **Padrão**: `data/diarymcp.sqlite`
- **Onde é usado**: `cloud/orchestrator/api.py:21`
- **Exemplo**:
  ```bash
  export DIARYMCP_DB_PATH=/app/data/diarymcp.sqlite
  ```
- **Docker**: Definido em `cloud/Dockerfile:10`
- **Kubernetes**: Definido em `deployment/k8s/diarymcp-deployment.yaml:21`

**Código relevante**:
```python
# cloud/orchestrator/api.py
db_path = os.environ.get("DIARYMCP_DB_PATH", "data/diarymcp.sqlite")
```

---

### 💻 **Local Agent**

#### `GIT_BRANCH`
- **Descrição**: Nome da branch Git atual (fallback quando GitPython não está disponível)
- **Padrão**: `"unknown"`
- **Onde é usado**: `local/agent/collector.py:118`
- **Exemplo**:
  ```bash
  export GIT_BRANCH=feature/auth
  ```

**Código relevante**:
```python
# local/agent/collector.py
def _get_branch_name(self) -> str:
    if self.repo:
        try:
            return self.repo.active_branch.name
        except Exception:
            pass
    return os.environ.get("GIT_BRANCH", "unknown")
```

---

## 🔄 COMO AS CONFIGURAÇÕES SÃO CARREGADAS

### 1. **Local Agent** (Máquina do Desenvolvedor)

#### Carregamento de Configuração:
```python
# local/agent/collector.py
def _load_config(self, config_path: Optional[str | Path]) -> Dict[str, Any]:
    if config_path:
        path = Path(config_path)
    else:
        # Padrão: .diary/config/manifest.yaml
        path = self.project_root / ".diary" / "config" / "manifest.yaml"
    
    if path.exists():
        return load_yaml(path)
    return {}
```

#### Carregamento de Credenciais:
```python
# local/agent/cli.py
def load_credentials(project_root: Path) -> Dict[str, Any]:
    credentials_path = project_root / ".diary" / "config" / "credentials.yaml"
    if not credentials_path.exists():
        raise FileNotFoundError(
            f"Credenciais não encontradas em {credentials_path}. "
            "Crie o arquivo a partir de local/config/credentials.example.yaml"
        )
    with credentials_path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}
```

#### Uso no Uploader:
```python
# local/agent/uploader.py
def __init__(
    self,
    api_url: str,
    signing_secret: Optional[bytes] = None,
    api_key: Optional[str] = None,
):
    self.api_url = api_url.rstrip("/")
    self.api_key = api_key
    # ...
    if self.api_key:
        headers["Authorization"] = f"Bearer {self.api_key}"
```

### 2. **Cloud Orchestrator** (Backend)

#### Inicialização do Contexto:
```python
# cloud/orchestrator/api.py
class AppContext:
    def __init__(self) -> None:
        # Variável de ambiente com fallback
        db_path = os.environ.get("DIARYMCP_DB_PATH", "data/diarymcp.sqlite")
        
        try:
            self.repository = DatabaseSessionRepository(db_path)
        except Exception:
            # Fallback para in-memory se falhar
            self.repository = InMemorySessionRepository()
        
        self.queue = QueueManager()
        self.consensus = ByzantineConsensus()
        self.agent_registry = build_default_agent_registry()
        self.dispatcher = AgentDispatcher(...)
```

### 3. **Pinecone Client** (Opcional)

#### Inicialização com Fallback:
```python
# cloud/storage/pinecone_client.py
class PineconeMemory:
    def __init__(
        self, 
        api_key: str | None = None, 
        environment: str | None = None, 
        index_name: str = "diarymcp"
    ) -> None:
        self._backend = "local"  # Fallback padrão
        
        # Só usa Pinecone se todas as dependências estiverem disponíveis
        if pinecone and SentenceTransformer and api_key and environment:
            pinecone.init(api_key=api_key, environment=environment)
            # ...
            self._backend = "pinecone"
        else:
            # Modo local sem Pinecone
            self._backend = "local"
```

**Nota**: Pinecone recebe credenciais via arquivo YAML, não variáveis de ambiente diretamente.

### 4. **Telegram Bot** (Opcional)

#### Inicialização:
```python
# cloud/telegram/bot.py
class DiaryMCPBot:
    def __init__(
        self, 
        token: str, 
        orchestrator_api: str, 
        *, 
        orchestrator_api_key: Optional[str] = None
    ) -> None:
        self.client = OrchestratorClient(orchestrator_api, api_key=orchestrator_api_key)
        # ...
```

**Nota**: Token do Telegram vem do arquivo `credentials.yaml`, não de variável de ambiente.

---

## 🐳 CONFIGURAÇÃO PARA DEPLOY

### Docker Compose

```yaml
# cloud/docker-compose.yaml
services:
  orchestrator:
    build:
      context: ..
      dockerfile: cloud/Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - ../data:/app/data
    environment:
      - DIARYMCP_DB_PATH=/app/data/diarymcp.sqlite
```

### Dockerfile

```dockerfile
# cloud/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Variável de ambiente padrão
ENV DIARYMCP_DB_PATH=/app/data/diarymcp.sqlite

EXPOSE 8000

CMD ["uvicorn", "cloud.orchestrator.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Kubernetes

```yaml
# deployment/k8s/diarymcp-deployment.yaml
apiVersion: apps/v1
kind: Deployment
spec:
  template:
    spec:
      containers:
        - name: orchestrator
          image: ghcr.io/example/diarymcp:latest
          ports:
            - containerPort: 8000
          env:
            - name: DIARYMCP_DB_PATH
              value: /data/diarymcp.sqlite
          volumeMounts:
            - name: data
              mountPath: /data
```

---

## 📝 EXEMPLOS DE USO

### 1. **Desenvolvimento Local**

```bash
# Configurar variável de ambiente (opcional)
export DIARYMCP_DB_PATH=./local_data/diarymcp.sqlite

# Rodar orquestrador
cd cloud
uvicorn orchestrator.api:app --reload

# Rodar captura local
cd local
python -m agent.cli capture "Minha nota da sessão"
```

### 2. **Docker Compose**

```bash
# Criar arquivo .env (opcional)
cat > .env << EOF
DIARYMCP_DB_PATH=/app/data/diarymcp.sqlite
EOF

# Rodar com docker-compose
cd cloud
docker-compose up
```

### 3. **Kubernetes**

```bash
# Criar Secret para credenciais (se necessário)
kubectl create secret generic diarymcp-secrets \
  --from-literal=db-path=/data/diarymcp.sqlite

# Aplicar deployment
kubectl apply -f deployment/k8s/diarymcp-deployment.yaml
```

### 4. **Configuração Completa Local**

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Criar estrutura de configuração
mkdir -p .diary/config

# 3. Copiar template de credenciais
cp local/config/credentials.example.yaml .diary/config/credentials.yaml

# 4. Editar credenciais
nano .diary/config/credentials.yaml
# Adicionar:
# - OpenAI API key
# - Telegram bot token (opcional)
# - Pinecone credentials (opcional)
# - Cloud API URL e key

# 5. Criar manifest (ou usar template)
cp local/config/.diary.yaml .diary/config/manifest.yaml

# 6. Configurar variáveis de ambiente (opcional)
export DIARYMCP_DB_PATH=./data/diarymcp.sqlite
export GIT_BRANCH=$(git branch --show-current)

# 7. Rodar captura
python -m local.agent.cli capture "Primeira captura"
```

---

## 🔒 SEGURANÇA E PRIVACIDADE

### ⚠️ **Arquivos Sensíveis**

1. **`.diary/config/credentials.yaml`**
   - **NÃO deve ser versionado** no Git
   - Contém chaves de API sensíveis
   - Já está no `.gitignore`

2. **Variáveis de Ambiente**
   - Use secrets do Kubernetes para produção
   - Use `.env` files com cuidado (não commitar)
   - Prefira arquivos de configuração locais para desenvolvimento

### 🛡️ **Anonimização**

O sistema automaticamente anonimiza dados sensíveis:
```python
# local/agent/anonymizer.py
ANONYMIZATION_PATTERNS = {
    r"sk-[a-zA-Z0-9]{20,}": "[OPENAI_KEY]",
    r"(?:api|secret|token)_key\s*[:=]\s*['\"]?[a-zA-Z0-9_-]{16,}": "[API_KEY]",
    # ...
}
```

---

## 📊 RESUMO DAS VARIÁVEIS

| Variável | Componente | Padrão | Obrigatória | Descrição |
|----------|------------|--------|-------------|-----------|
| `DIARYMCP_DB_PATH` | Cloud | `data/diarymcp.sqlite` | ❌ | Caminho do banco SQLite |
| `GIT_BRANCH` | Local | `"unknown"` | ❌ | Branch Git (fallback) |

---

## 🔄 FLUXO DE CONFIGURAÇÃO

```
┌─────────────────────────────────────────────────────────┐
│                    INICIALIZAÇÃO                         │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
        ┌─────────────────────────────────┐
        │  Local Agent                    │
        │  ┌───────────────────────────┐  │
        │  │ 1. Carrega manifest.yaml  │  │
        │  │ 2. Carrega credentials.yaml│  │
        │  │ 3. Usa GIT_BRANCH (env)    │  │
        │  └───────────────────────────┘  │
        └─────────────────────────────────┘
                          │
                          ▼
        ┌─────────────────────────────────┐
        │  Cloud Orchestrator             │
        │  ┌───────────────────────────┐  │
        │  │ 1. Lê DIARYMCP_DB_PATH   │  │
        │  │    (env com fallback)     │  │
        │  │ 2. Inicializa repository  │  │
        │  │ 3. Fallback in-memory se  │  │
        │  │    falhar                 │  │
        │  └───────────────────────────┘  │
        └─────────────────────────────────┘
                          │
                          ▼
        ┌─────────────────────────────────┐
        │  Serviços Opcionais              │
        │  ┌───────────────────────────┐  │
        │  │ • Pinecone (via YAML)     │  │
        │  │ • Telegram (via YAML)    │  │
        │  │ • OpenAI (via YAML)       │  │
        │  └───────────────────────────┘  │
        └─────────────────────────────────┘
```

---

## 💡 BOAS PRÁTICAS

### ✅ **Recomendado**

1. **Desenvolvimento Local**:
   - Use arquivos YAML para configuração
   - Variáveis de ambiente apenas para overrides
   - Mantenha `.diary/config/credentials.yaml` local

2. **Produção/Docker**:
   - Use variáveis de ambiente para configurações
   - Use secrets para credenciais sensíveis
   - Documente todas as variáveis necessárias

3. **Fallbacks**:
   - Sempre forneça valores padrão
   - Degradação graciosa quando serviços opcionais não estão disponíveis

### ❌ **Evitar**

1. **Não commitar**:
   - `credentials.yaml`
   - Arquivos `.env` com secrets
   - Chaves de API

2. **Não hardcodar**:
   - URLs de API
   - Credenciais
   - Caminhos absolutos

---

## 🔍 TROUBLESHOOTING

### Problema: "Credenciais não encontradas"
```bash
# Solução: Criar arquivo de credenciais
cp local/config/credentials.example.yaml .diary/config/credentials.yaml
# Editar e adicionar suas chaves
```

### Problema: "Database path not found"
```bash
# Solução: Criar diretório ou definir variável
mkdir -p data
export DIARYMCP_DB_PATH=./data/diarymcp.sqlite
```

### Problema: "Git branch unknown"
```bash
# Solução: Definir variável ou instalar GitPython
export GIT_BRANCH=$(git branch --show-current)
# OU
pip install gitpython
```

---

## 📚 REFERÊNCIAS

- **Configuração Local**: `local/config/.diary.yaml`
- **Credenciais**: `local/config/credentials.example.yaml`
- **Código Principal**:
  - `cloud/orchestrator/api.py` - Variável `DIARYMCP_DB_PATH`
  - `local/agent/collector.py` - Variável `GIT_BRANCH`
  - `local/agent/cli.py` - Carregamento de credenciais
- **Deploy**:
  - `cloud/Dockerfile` - Variáveis Docker
  - `cloud/docker-compose.yaml` - Variáveis Compose
  - `deployment/k8s/diarymcp-deployment.yaml` - Variáveis K8s

---

*Documentação atualizada para DiaryMCP v2 - Branch atual: `v2`*
