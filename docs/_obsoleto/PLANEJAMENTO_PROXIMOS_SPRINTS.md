# 📋 Planejamento - Próximos Sprints do DiaryMCP v2

**Contexto**: DiaryMCP como ferramenta **pessoal e local** para desenvolvedores individuais
**Foco**: Facilidade, intuição, automação máxima, zero configuração
**Filosofia**: "Install and forget" - funciona no background automaticamente

---

## 🎯 Visão Geral das Melhorias

| # | Melhoria | Complexidade | Impacto | Automação | Prioridade Sugerida |
|---|----------|--------------|---------|-----------|---------------------|
| 6 | Fila Persistente (Redis/RabbitMQ) | Alta | Médio | - | ⭐⭐⭐ Média |
| 7 | Consenso Bizantino Real | Alta | Baixo | - | ⭐ Baixa |
| 8 | Bot Telegram Completo | Média | Médio | - | ⭐⭐ Média-Baixa |
| 9 | Thread-Safety (PostgreSQL) | Média | Alto | - | ⭐⭐⭐⭐ Alta |
| 10 | Padronização de Idioma | Baixa | Médio | - | ⭐⭐⭐ Média |
| **11** | **Auto-Capture Inteligente** | Média | **MUITO ALTO** | ✅ **SIM** | ⭐⭐⭐⭐⭐ **CRÍTICA** |
| **12** | **Busca Semântica Local** | Média | **MUITO ALTO** | ✅ **SIM** | ⭐⭐⭐⭐⭐ **CRÍTICA** |

---

## 📊 Melhoria #6: Fila Persistente com Redis/RabbitMQ

### 🎯 Problema
- Atualmente usa `asyncio.Queue` in-memory
- **Perde todos os jobs** se o processo morrer
- Não há recuperação de falhas
- Não persiste estado entre restarts

### 💡 Solução Proposta

#### Opção A: Redis (Recomendado para uso individual)
```python
import redis
from rq import Queue

redis_conn = redis.Redis(host='localhost', port=6379)
queue = Queue('captures', connection=redis_conn)

# Enqueue
job = queue.enqueue(process_capture, payload)

# Worker
worker = Worker(['captures'], connection=redis_conn)
worker.work()
```

**Vantagens**:
- ✅ Simples de instalar (`docker run -d redis`)
- ✅ Leve (50MB RAM)
- ✅ Persistência automática
- ✅ Retry automático

**Desvantagens**:
- ❌ Mais uma dependência (Redis)
- ❌ Overhead para uso local

#### Opção B: SQLite como Fila (Mais simples!)
```python
# Usa SQLite como fila persistente
# Sem dependências externas!
import sqlite3
from queue import Queue

class SQLiteQueue:
    def __init__(self, db_path):
        self.conn = sqlite3.connect(db_path)
        self._create_table()

    def enqueue(self, job):
        self.conn.execute("INSERT INTO queue (payload, status) VALUES (?, 'pending')", (json.dumps(job),))

    def dequeue(self):
        row = self.conn.execute("SELECT * FROM queue WHERE status='pending' LIMIT 1").fetchone()
        if row:
            self.conn.execute("UPDATE queue SET status='processing' WHERE id=?", (row[0],))
            return json.loads(row[1])
```

**Vantagens**:
- ✅ **Zero dependências externas**
- ✅ Já usa SQLite no projeto
- ✅ Persiste automaticamente
- ✅ Simples de implementar

**Desvantagens**:
- ❌ Menos escalável (mas OK para uso individual)
- ❌ Precisa de locking apropriado

### 📈 Impacto no Usuário
- ✅ **Não perde capturas** se o processo crashar
- ✅ Pode reiniciar sem perder trabalho
- ⚠️ Pode adicionar complexidade de setup (se Redis)

### 🔧 Complexidade Técnica
**Alta** (Redis) ou **Média** (SQLite)

### ⚖️ Recomendação para Uso Individual
**Use SQLite como fila!** Zero configuração adicional, já está no projeto.

### 📅 Estimativa
- SQLite Queue: **2-3 dias**
- Redis/RQ: **4-5 dias**

### 🎖️ Prioridade
⭐⭐⭐ **Média** - Importante mas não crítico para uso local (crashes são raros)

---

## 🧠 Melhoria #7: Consenso Bizantino Real

### 🎯 Problema
- Algoritmo atual é apenas **agregação por votos**
- Não detecta agentes maliciosos/defeituosos
- Não valida consistência
- Nome "bizantino" é enganoso

### 💡 Solução Proposta

Implementar consenso bizantino de verdade com:

1. **Validação de assinaturas**
```python
class ByzantineTolerantConsensus:
    def achieve_consensus(self, agent_results):
        # 1. Validar cada resultado
        validated = self._validate_agents(agent_results)

        # 2. Detectar outliers (agentes suspeitos)
        outliers = self._detect_outliers(validated)

        # 3. Excluir outliers
        trusted = {k: v for k, v in validated.items() if k not in outliers}

        # 4. Consensus com trusted agents
        return self._aggregate(trusted)

    def _detect_outliers(self, results):
        """Detecta agentes que divergem muito da maioria."""
        # Calcula similarity entre todos os resultados
        # Remove agentes com similarity < threshold
        ...
```

2. **Quorum mínimo**: Requer N agentes concordando

3. **Proof of work**: Cada agente assina seu resultado

### 📈 Impacto no Usuário
- ✅ Mais confiável em análises
- ❓ **Usuário nem nota a diferença** (funcionalidade interna)

### 🔧 Complexidade Técnica
**Alta** - Requer teoria de consenso distribuído

### ⚖️ Recomendação para Uso Individual
**Baixa prioridade**. Para um usuário local rodando seus próprios agentes, não há "agentes bizantinos". Faz mais sentido para uso em times.

### 📅 Estimativa
**1-2 semanas**

### 🎖️ Prioridade
⭐ **Baixa** - Over-engineering para uso individual

---

## 🤖 Melhoria #8: Bot Telegram Completo

### 🎯 Problema
- Bot atual tem apenas 3 comandos (`/start`, `/status`, `/last`)
- Documentação promete 15+ comandos
- Faltam features úteis

### 💡 Solução Proposta

Adicionar comandos essenciais:

#### Comandos de Consulta
```python
/last              # Última sessão
/today             # Resumo do dia
/week              # Resumo da semana
/search <termo>    # Buscar em sessões
/stats             # Estatísticas gerais
```

#### Comandos de Análise
```python
/insights          # Insights recentes
/patterns          # Padrões identificados
/hotspots          # Arquivos com mais churn
/todos             # TODOs consolidados
```

#### Comandos de Produtividade
```python
/focus             # Score de foco
/compare           # Comparar períodos
/goals             # Metas de código
```

#### Comandos de Configuração
```python
/config            # Ver configuração
/notify on/off     # Toggle notificações
/export            # Exportar dados
```

### 📈 Impacto no Usuário
- ✅ **Acesso mobile** às análises
- ✅ **Notificações push** de insights
- ❓ Requer Telegram instalado

### 🔧 Complexidade Técnica
**Média** - Implementação direta, muita repetição

### ⚖️ Recomendação para Uso Individual
**Média prioridade**. Útil se o usuário quer acesso mobile, mas não essencial. Muitos devs preferem terminal/CLI.

### 📅 Estimativa
**1 semana** (15-20 comandos)

### 🎖️ Prioridade
⭐⭐ **Média-Baixa** - Nice to have, não essencial

---

## 🔒 Melhoria #9: Thread-Safety e PostgreSQL

### 🎯 Problema
```python
# cloud/storage/database.py:19
sqlite3.connect(self.db_path, check_same_thread=False)
```

- SQLite com `check_same_thread=False` pode causar race conditions
- Múltiplas requisições simultâneas podem corromper dados
- Não há connection pooling

### 💡 Solução Proposta

#### Opção A: Connection Pooling para SQLite
```python
from contextlib import contextmanager
import threading
import sqlite3

class ThreadSafeSQLiteRepo:
    def __init__(self, db_path):
        self.db_path = db_path
        self._local = threading.local()
        self._lock = threading.Lock()

    def _get_connection(self):
        if not hasattr(self._local, 'conn'):
            self._local.conn = sqlite3.connect(self.db_path)
        return self._local.conn

    @contextmanager
    def transaction(self):
        with self._lock:
            conn = self._get_connection()
            try:
                yield conn
                conn.commit()
            except:
                conn.rollback()
                raise

    def store_session(self, session):
        with self.transaction() as conn:
            conn.execute("INSERT INTO sessions ...", ...)
```

**Vantagens**:
- ✅ Thread-safe
- ✅ Zero dependências externas
- ✅ Mantém simplicidade do SQLite

#### Opção B: Migrar para PostgreSQL
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

engine = create_engine(
    'postgresql://user:pass@localhost/diarymcp',
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10
)
Session = sessionmaker(bind=engine)
```

**Vantagens**:
- ✅ Production-grade
- ✅ Connection pooling nativo
- ✅ Mais performático em concorrência

**Desvantagens**:
- ❌ Requer PostgreSQL instalado
- ❌ Mais complexo para usuário individual
- ❌ Overhead de setup

### 📈 Impacto no Usuário

**SQLite Thread-Safe**:
- ✅ **Zero mudanças** no workflow
- ✅ Mais estável
- ✅ Sem bugs de concorrência

**PostgreSQL**:
- ⚠️ Requer instalar e configurar Postgres
- ❌ Complexidade desnecessária para uso local

### 🔧 Complexidade Técnica
**Média** (SQLite) ou **Alta** (PostgreSQL)

### ⚖️ Recomendação para Uso Individual
**Use SQLite com thread-safety!** PostgreSQL é overkill para um desenvolvedor local.

### 📅 Estimativa
- SQLite Thread-Safe: **2-3 dias**
- PostgreSQL: **1 semana**

### 🎖️ Prioridade
⭐⭐⭐⭐ **Alta** - Crítico para estabilidade, especialmente se usar FastAPI com workers múltiplos

---

## 🌐 Melhoria #10: Padronização de Idioma

### 🎯 Problema
- Campos misturados: `prioridade` vs `priority`, `ação` vs `action`
- Consenso precisa mapear ambos
- Código confuso
- Inconsistência na experiência

### 💡 Solução Proposta

**Escolher INGLÊS** (padrão internacional para código)

#### Mudanças necessárias:

1. **Schemas e contratos**
```yaml
# Antes
decision:
  prioridade: high
  ação: "Refatorar"
  benefício: "Melhor código"

# Depois
decision:
  priority: high
  action: "Refactor"
  benefit: "Better code"
```

2. **Prompts de LLM**
```python
# Atualizar todos os prompts para inglês
ARCHITECT_PROMPT = """...
Return JSON with this structure:
{
    "decisions": [...],
    "tradeoffs": [...],
    "risks": [...],
    "recommendations": [
        {
            "priority": "high|medium|low",
            "action": "...",
            "benefit": "..."
        }
    ]
}
"""
```

3. **Código Python**
```python
# Antes
def _infer_risks(self, git: Dict) -> List[Dict]:
    risks.append({
        "tipo": "merge_conflict",
        "severidade": "high",
        "descrição": "Conflitos pendentes",
        "mitigacao": "Resolver conflitos"
    })

# Depois
def _infer_risks(self, git: Dict) -> List[Dict]:
    risks.append({
        "type": "merge_conflict",
        "severity": "high",
        "description": "Pending conflicts",
        "mitigation": "Resolve conflicts"
    })
```

4. **Consenso**
```python
# Remover mapeamento dual
description = risk.get("description")  # Só inglês
severity = risk.get("severity")        # Só inglês
```

### 📈 Impacto no Usuário
- ✅ **Código mais limpo**
- ✅ Mais fácil para contribuições
- ✅ Alinhado com padrões internacionais
- ⚠️ Breaking change (precisa migração de dados antigos)

### 🔧 Complexidade Técnica
**Baixa** - Buscar e substituir, porém trabalhoso

### 📅 Estimativa
**3-4 dias** (muitos arquivos para atualizar)

### 🎖️ Prioridade
⭐⭐⭐ **Média** - Importante para longo prazo, não urgente

---

## 🚀 Melhoria #11: Auto-Capture Inteligente ⭐ NOVA

### 🎯 Problema
- Usuário precisa **lembrar** de rodar `.diary/capture.sh`
- Perde capturas quando esquece
- Friction no workflow
- Não é "install and forget"

### 💡 Solução Proposta

#### A. Git Hooks Automáticos (Mais simples)
```bash
# .git/hooks/post-commit (instalado automaticamente)
#!/bin/bash
# Auto-capture após cada commit

# Captura em background, não bloqueia commit
(.diary/capture.sh "Auto-capture: commit $(git log -1 --pretty=%h)" &> .diary/logs/auto-capture.log &)

echo "📸 DiaryMCP: Sessão capturada automaticamente"
```

**Triggers**:
- ✅ `post-commit` - Após cada commit
- ✅ `post-merge` - Após merges
- ✅ `post-checkout` - Ao trocar de branch

#### B. Daemon de Monitoramento (Mais avançado)
```python
# .diary/daemon.py
import time
import watchdog
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class DiaryWatcher(FileSystemEventHandler):
    def __init__(self):
        self.last_capture = time.time()
        self.min_interval = 300  # 5 minutos
        self.changes_count = 0

    def on_modified(self, event):
        if event.src_path.endswith(('.py', '.js', '.ts', '.java')):
            self.changes_count += 1

            # Auto-capture se:
            # - Passaram 5+ minutos desde última captura
            # - E houve 10+ mudanças em arquivos de código
            now = time.time()
            if (now - self.last_capture > self.min_interval and
                self.changes_count >= 10):

                self.trigger_capture()
                self.last_capture = now
                self.changes_count = 0

    def trigger_capture(self):
        subprocess.run(['.diary/capture.sh', 'Auto-capture'])
```

**Triggers inteligentes**:
- ✅ Após N mudanças em código
- ✅ A cada X minutos (se houver atividade)
- ✅ Quando testes rodam
- ✅ Quando build completa

#### C. Integração com IDEs
```json
// .vscode/tasks.json
{
    "version": "2.0.0",
    "tasks": [
        {
            "label": "DiaryMCP Auto-Capture",
            "type": "shell",
            "command": ".diary/capture.sh 'Auto-capture from VSCode'",
            "problemMatcher": [],
            "runOptions": {
                "runOn": "folderOpen"  // Roda ao abrir projeto
            }
        }
    ]
}
```

#### D. Configuração Simples
```yaml
# .diary/config/manifest.yaml
auto_capture:
  enabled: true
  mode: git-hooks  # git-hooks | daemon | manual

  git_hooks:
    post_commit: true
    post_merge: true
    post_checkout: true

  daemon:
    min_interval_seconds: 300
    min_changes: 10
    watch_extensions: ['.py', '.js', '.ts', '.java', '.go']

  smart_triggers:
    on_test_run: true
    on_build_complete: true
    on_branch_switch: true
```

### 📈 Impacto no Usuário
✅ **ZERO FRICÇÃO!** Instala e esquece
✅ **Nunca perde capturas**
✅ **Histórico completo** automaticamente
✅ **Workflow natural** - não precisa pensar

### 🔧 Complexidade Técnica
**Média**:
- Git hooks: Fácil (1 dia)
- Daemon: Médio (3-4 dias)
- IDE integration: Fácil (1 dia)

### 📅 Estimativa
- **MVP (Git hooks)**: 2 dias
- **Completo (Daemon + IDE)**: 1 semana

### 🎖️ Prioridade
⭐⭐⭐⭐⭐ **CRÍTICA** - Essencial para adoção. Diferencial competitivo!

### 💎 Valor Único
"Install once, never think about it again"

---

## 🔍 Melhoria #12: Busca Semântica Local ⭐ NOVA

### 🎯 Problema
- Usuário quer encontrar: "Quando trabalhei naquele bug de autenticação?"
- Busca por keywords não funciona bem
- Pinecone requer cloud, configuração, custos
- Dados ficam em serviço externo (privacy concern)

### 💡 Solução Proposta

#### Embeddings Locais com Sentence-Transformers

```python
# .diary/search/semantic_search.py
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

class LocalSemanticSearch:
    def __init__(self, db_path):
        # Modelo local, pequeno e rápido
        self.model = SentenceTransformer('all-MiniLM-L6-v2')  # 80MB, rápido
        self.db = sqlite3.connect(db_path)
        self.index = self._load_or_create_index()

    def index_session(self, session):
        """Indexa uma sessão para busca."""
        # Combina narrativas + decisões + riscos
        text = self._prepare_text(session)

        # Gera embedding
        embedding = self.model.encode([text])[0]

        # Salva no FAISS index (busca ultra-rápida)
        self.index.add(np.array([embedding]))

        # Salva metadados no SQLite
        self.db.execute(
            "INSERT INTO embeddings (session_hash, embedding, text) VALUES (?, ?, ?)",
            (session['session_hash'], embedding.tobytes(), text)
        )

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Busca semântica por query em linguagem natural."""
        # Gera embedding da query
        query_embedding = self.model.encode([query])[0]

        # Busca no FAISS (super rápido, mesmo com milhares de sessões)
        distances, indices = self.index.search(
            np.array([query_embedding]),
            k=top_k
        )

        # Recupera sessões
        results = []
        for i, idx in enumerate(indices[0]):
            session = self._get_session_by_index(idx)
            results.append({
                'session': session,
                'similarity': 1 - distances[0][i],  # Converte distância para similarity
                'rank': i + 1
            })

        return results

    def _prepare_text(self, session):
        """Prepara texto representativo da sessão."""
        parts = []

        # Narrativas
        if 'narrative' in session:
            parts.append(session['narrative'].get('technical', ''))
            parts.append(session['narrative'].get('personal', ''))

        # Decisões
        for decision in session.get('decisions', []):
            parts.append(decision.get('description', ''))

        # Riscos
        for risk in session.get('risks', []):
            parts.append(risk.get('description', ''))

        # TODOs
        for todo in session.get('todos', []):
            parts.append(todo.get('text', ''))

        return ' '.join(filter(None, parts))
```

#### CLI para Busca
```bash
# .diary/search.sh
#!/bin/bash

# Busca semântica via CLI
.diary/.venv/bin/python3 << EOF
from diary.search import LocalSemanticSearch

searcher = LocalSemanticSearch('.diary/data/diarymcp.sqlite')
results = searcher.search("$1", top_k=5)

print("🔍 Buscando por: '$1'\n")
for r in results:
    print(f"#{r['rank']} - Similarity: {r['similarity']:.2f}")
    print(f"   Session: {r['session']['session_hash']}")
    print(f"   Date: {r['session']['metadata']['timestamp']}")
    print(f"   Branch: {r['session']['git']['branch']}")
    print(f"   Summary: {r['session']['narrative']['technical'][:100]}...")
    print()
EOF
```

#### Uso
```bash
# Buscar por conceito
.diary/search.sh "authentication bug with JWT tokens"

# Resultado:
# 🔍 Buscando por: 'authentication bug with JWT tokens'
#
# #1 - Similarity: 0.87
#    Session: abc123def
#    Date: 2025-11-20T14:30:00Z
#    Branch: fix/auth-jwt
#    Summary: Fixed JWT token validation in auth middleware. The bug was...
#
# #2 - Similarity: 0.72
#    Session: xyz789abc
#    Date: 2025-11-15T10:15:00Z
#    Branch: feature/oauth
#    Summary: Implemented OAuth2 authentication. Integrated with existing...
```

#### Integração com Web UI (Futuro)
```html
<!-- .diary/web/search.html -->
<input type="text" id="search" placeholder="Buscar: 'problema de performance', 'bug de login', etc.">
<div id="results">
    <!-- Resultados aparecem aqui, ranked por relevância -->
</div>
```

### 📈 Impacto no Usuário
✅ **Encontra QUALQUER sessão** por conceito
✅ **Totalmente local** - zero cloud
✅ **Privacy-first** - dados nunca saem da máquina
✅ **Rápido** - FAISS busca milhares de docs em ms
✅ **Zero configuração** - funciona out-of-the-box

**Exemplos de buscas**:
- "When did I work on the Redis cache implementation?"
- "Sessions about database performance issues"
- "Bug fixes related to user authentication"
- "Refactorings in the API layer"

### 🔧 Complexidade Técnica
**Média**:
- Sentence-transformers: Já está nas deps
- FAISS: Fácil de instalar (`pip install faiss-cpu`)
- Indexação: Simples
- CLI: Trivial

### 📅 Estimativa
**4-5 dias**:
- Dia 1-2: Implementar indexação e busca
- Dia 3: CLI
- Dia 4: Otimização e testes
- Dia 5: Documentação

### 💾 Requisitos
- `sentence-transformers` (já instalado)
- `faiss-cpu` (~50MB)
- Modelo `all-MiniLM-L6-v2` (~80MB, download automático)

**Total overhead**: ~130MB (uma vez)

### 🎖️ Prioridade
⭐⭐⭐⭐⭐ **CRÍTICA** - Killer feature! Transforma DiaryMCP de "logger" em "knowledge base pessoal"

### 💎 Valor Único
"Google para o seu próprio código e decisões"

---

## 📊 Matriz de Decisão

### Por Prioridade (Uso Individual)

| Prioridade | Melhoria | Esforço | ROI | Automação |
|------------|----------|---------|-----|-----------|
| 🔥🔥🔥🔥🔥 | **#11 - Auto-Capture** | 1 semana | MUITO ALTO | ✅ Total |
| 🔥🔥🔥🔥🔥 | **#12 - Busca Semântica** | 1 semana | MUITO ALTO | ✅ Auto-index |
| 🔥🔥🔥🔥 | #9 - Thread-Safety | 2-3 dias | Alto | ❌ |
| 🔥🔥🔥 | #10 - Padronizar Idioma | 3-4 dias | Médio | ❌ |
| 🔥🔥🔥 | #6 - Fila Persistente | 2-3 dias | Médio | ❌ |
| 🔥🔥 | #8 - Bot Telegram | 1 semana | Médio | ⚠️ Parcial |
| 🔥 | #7 - Consenso Bizantino | 2 semanas | Baixo | ❌ |

### Por Esforço vs Valor (Quick Wins)

```
                  ALTO VALOR
                      │
    #11 Auto-Capture  │  #12 Busca Semântica
    (1 semana)        │  (1 semana)
                      │
    ──────────────────┼──────────────────
                      │
    #9 Thread-Safety  │  #8 Bot Telegram
    (3 dias)          │  (1 semana)
                      │
                  BAIXO VALOR
```

### Roadmap Sugerido

#### 🚀 Sprint 1 (2 semanas) - **AUTOMAÇÃO**
**Objetivo**: Install and forget

- [ ] #11 - Auto-Capture Inteligente (1 semana)
  - Git hooks
  - Daemon de monitoramento
  - Configuração simples

- [ ] #12 - Busca Semântica Local (1 semana)
  - Indexação com sentence-transformers
  - FAISS para busca rápida
  - CLI de busca

**Entrega**: Desenvolvedor instala, nunca mais pensa, e pode buscar qualquer sessão

#### 🔧 Sprint 2 (1 semana) - **ESTABILIDADE**
**Objetivo**: Zero bugs, rock-solid

- [ ] #9 - Thread-Safety com SQLite (3 dias)
  - Connection pooling
  - Locking apropriado
  - Testes de concorrência

- [ ] #10 - Padronizar Idioma para Inglês (3 dias)
  - Migrar todos os campos
  - Atualizar prompts LLM
  - Atualizar docs

**Entrega**: Sistema estável e consistente

#### 🎁 Sprint 3 (1-2 semanas) - **POLISH**
**Objetivo**: Nice to have features

- [ ] #6 - Fila Persistente com SQLite (3 dias)
- [ ] #8 - Bot Telegram Completo (1 semana) - OPCIONAL

**Entrega**: Features extras para power users

#### ❌ Não fazer (agora)
- #7 - Consenso Bizantino (over-engineering para uso individual)

---

## 🎯 Recomendação Final

### Para Uso Individual (1 desenvolvedor)

**FAÇA PRIMEIRO (Crítico)**:
1. ✅ **#11 - Auto-Capture** - Essencial para adoção
2. ✅ **#12 - Busca Semântica** - Diferencial competitivo

**FAÇA DEPOIS (Importante)**:
3. ✅ #9 - Thread-Safety
4. ✅ #10 - Padronização

**OPCIONAL**:
5. ⚠️ #6 - Fila Persistente (use SQLite queue)
6. ⚠️ #8 - Bot Telegram (se usar mobile)

**NÃO FAÇA**:
7. ❌ #7 - Consenso Bizantino (desnecessário)

### Por que #11 e #12 são CRÍTICAS?

#### #11 - Auto-Capture
- ❌ **Sem isso**: Usuário esquece de capturar → dados incompletos → ferramenta inútil
- ✅ **Com isso**: Zero esforço → dados completos → insights valiosos

#### #12 - Busca Semântica
- ❌ **Sem isso**: "Tenho 500 sessões mas não acho nada" → frustração
- ✅ **Com isso**: "Quando trabalhei nisso?" → resposta em 2 segundos → valor real

---

## 📖 Próximos Passos

1. **Revisar este documento** e decidir prioridades
2. **Criar issues** no GitHub para melhorias escolhidas
3. **Começar com #11 e #12** (maior impacto)
4. **Iterar baseado em feedback**

---

**Data**: 28/11/2025
**Versão**: 1.0
**Autor**: Análise técnica DiaryMCP v2
