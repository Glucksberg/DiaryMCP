# Busca Semântica Local (#12)

## Visão Geral

A Busca Semântica Local permite que você encontre capturas do DiaryMCP usando linguagem natural, sem precisar lembrar datas exatas, nomes de arquivos ou palavras-chave específicas.

Em vez de buscar palavras exatas, o sistema entende o **significado** da sua query e retorna capturas semanticamente relacionadas.

## Como Funciona

### Tecnologias

- **sentence-transformers**: Gera embeddings semânticos localmente (sem API calls)
- **FAISS**: Busca vetorial ultra-rápida
- **SQLite**: Metadados e filtragem

### Modelo

Por padrão, usa `all-MiniLM-L6-v2`:
- Leve: ~80MB
- Rápido: ~100ms por query
- Multilíngue: Funciona com português e inglês
- Alta qualidade para tarefas de busca

### Pipeline

1. **Indexação** (uma vez):
   - Lê entradas de `.diary/data/entries/`
   - Extrai texto pesquisável (message, branch, files, TODOs)
   - Gera embedding vetorial (384 dimensões)
   - Armazena em FAISS index + SQLite DB

2. **Busca** (a cada query):
   - Converte query em embedding
   - Busca vetores similares no FAISS
   - Retorna top-k resultados ordenados por similaridade

## Instalação

### Dependências

```bash
# Instalar dependências de busca
pip install sentence-transformers faiss-cpu

# Ou via requirements.txt
pip install -r requirements.txt
```

### Indexação Inicial

```bash
# Indexar todas as entradas existentes
.diary/search.sh --index
```

Saída esperada:
```
📚 Indexing all diary entries...

✓ Indexing complete!
  • New entries indexed: 42
  • Total entries: 42
  • Date range: 2025-01-01T10:30:00 to 2025-01-15T18:45:00
```

## Uso Básico

### Buscar por Conceito

```bash
# Busca semântica simples
.diary/search.sh "authentication bug with JWT tokens"

# Exemplo de resultado:
# Found 5 results:
#
# 1. [2025-01-10T14:30:00] (similarity: 92.3%)
#    📝 Fix JWT validation in auth middleware
#    🌿 feature/auth | 📄 3 files
#    🔗 a1b2c3d4
#    💬 Message: Fix JWT validation || Files: auth.py, middleware.py...
#    📁 /path/to/.diary/data/entries/2025-01-10T14-30-00.json
```

### Número de Resultados

```bash
# Retornar apenas top 3
.diary/search.sh --top-k 3 "performance optimization"
```

### Filtros

```bash
# Buscar apenas na branch main
.diary/search.sh --branch main "refactoring"

# Buscar capturas com pelo menos 5 arquivos modificados
.diary/search.sh --min-files 5 "database migration"

# Combinar filtros
.diary/search.sh --branch feature/new-ui --min-files 3 "responsive design"
```

## Comandos Disponíveis

### --index

Indexa todas as entradas:

```bash
.diary/search.sh --index

# Force re-index (útil se índice corrompido)
# Atualmente não há flag --force, mas você pode deletar .diary/search/ e re-indexar
rm -rf .diary/search/
.diary/search.sh --index
```

### --stats

Mostra estatísticas do índice:

```bash
.diary/search.sh --stats

# Saída:
# 📊 Index Statistics:
#   • Total entries: 42
#   • Earliest: 2025-01-01T10:30:00
#   • Latest: 2025-01-15T18:45:00
#   • Index: /path/to/.diary/search/faiss.index
#   • Database: /path/to/.diary/search/entries.db
```

### --recent

Mostra entradas recentes (sem busca semântica):

```bash
# 10 entradas mais recentes (padrão)
.diary/search.sh --recent

# 20 entradas mais recentes
.diary/search.sh --recent 20
```

### --help

Mostra ajuda completa:

```bash
.diary/search.sh --help
```

## Auto-Indexação

**Entradas são indexadas automaticamente** quando capturadas:

```bash
# Fazer uma captura
.diary/capture.sh "implementing new feature"

# Saída inclui:
# 📝 Entrada salva: 2025-01-15T18-45-00.json
# ✅ Captura enviada com sucesso!

# A entrada já está indexada e pesquisável!
.diary/search.sh "new feature"
```

Isso funciona para:
- ✅ Capturas manuais (`.diary/capture.sh`)
- ✅ Git hooks (post-commit, post-merge, post-checkout)
- ✅ Daemon auto-capture

## Casos de Uso

### 1. Encontrar quando você trabalhou em algo

```bash
.diary/search.sh "worked on authentication"
```

### 2. Revisar mudanças em uma área do código

```bash
.diary/search.sh "database schema changes"
```

### 3. Encontrar bugs relacionados

```bash
.diary/search.sh "bug in payment processing"
```

### 4. Rastrear experimentos

```bash
.diary/search.sh "testing performance of new algorithm"
```

### 5. Revisar TODOs antigos

```bash
.diary/search.sh "TODO refactor this later"
```

## Entendendo Scores de Similaridade

Os scores vão de 0% a 100%:

- **>90%**: Altamente relevante (provavelmente exatamente o que você procura)
- **80-90%**: Muito relevante (forte match semântico)
- **70-80%**: Relevante (pode ser útil)
- **60-70%**: Parcialmente relevante (contexto relacionado)
- **<60%**: Pouco relevante (talvez tangencial)

## Performance

### Indexação

- **Primeira indexação**: ~1-2s por entrada (download do modelo + indexação)
- **Modelos futuros**: ~0.1s por entrada (modelo já em cache)
- **Re-indexação**: Skipa entradas já indexadas

### Busca

- **Query típica**: ~100-200ms
- **Query com muitos resultados**: ~300-500ms
- **Offline**: Funciona 100% offline (sem API calls)

### Armazenamento

- **FAISS index**: ~1.5KB por entrada
- **SQLite DB**: ~500 bytes por entrada
- **Total**: ~2KB overhead por entrada

Exemplo: 1000 entradas = ~2MB de índices

## Estrutura de Dados

### Diretório de Busca

```
.diary/search/
├── faiss.index         # FAISS vector index (binário)
├── metadata.pkl        # Metadados Python (pickle)
└── entries.db          # SQLite database
```

### Schema SQLite

```sql
CREATE TABLE entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_id TEXT UNIQUE NOT NULL,
    timestamp TEXT NOT NULL,
    message TEXT,
    branch TEXT,
    commit_hash TEXT,
    files_changed INTEGER,
    file_path TEXT NOT NULL,
    indexed_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_timestamp ON entries(timestamp);
CREATE INDEX idx_entry_id ON entries(entry_id);
```

## Troubleshooting

### "Search dependencies not installed"

```bash
pip install sentence-transformers faiss-cpu
```

### "No index found"

```bash
# Criar índice inicial
.diary/search.sh --index
```

### "Model download fails"

Se o download do modelo falhar (proxy, firewall, etc.):

```bash
# Pre-download do modelo manualmente
python3 -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Depois indexar
.diary/search.sh --index
```

### Resultados irrelevantes

- **Pouco conteúdo indexado**: Capture mais sessões antes de buscar
- **Query muito genérica**: Seja mais específico
- **Índice desatualizado**: Re-indexe com `rm -rf .diary/search/ && .diary/search.sh --index`

### Performance lenta

```bash
# Verificar tamanho do índice
.diary/search.sh --stats

# Se muito grande (>10k entradas), considere:
# - Usar modelo maior (mais preciso mas mais lento)
# - Arquivar entradas antigas
# - Aumentar top-k gradualmente
```

## Configuração Avançada

### Trocar Modelo

Edite `local/search/indexer.py` e `local/search/searcher.py`:

```python
# Modelo padrão (rápido, bom para maioria dos casos)
model_name = "all-MiniLM-L6-v2"  # 384 dims, 80MB

# Modelos alternativos:
# - "all-mpnet-base-v2"           # 768 dims, melhor qualidade, mais lento
# - "paraphrase-multilingual-MiniLM-L12-v2"  # Melhor para multilíngue
```

Após trocar modelo, **re-indexe tudo**:

```bash
rm -rf .diary/search/
.diary/search.sh --index
```

### Customizar Texto Pesquisável

Edite `local/search/indexer.py`, método `index_entry()`:

```python
# Adicionar mais campos ao searchable_text
text_parts.append(f"Author: {entry.get('author')}")
text_parts.append(f"Tags: {', '.join(entry.get('tags', []))}")
```

## Integração Programática

### Python API

```python
from pathlib import Path
from local.search.searcher import EntrySearcher

# Criar searcher
searcher = EntrySearcher(Path.cwd() / ".diary")

# Buscar
results = searcher.search("authentication bug", top_k=5)

for r in results:
    print(f"{r['timestamp']}: {r['message']} (score: {r['similarity_score']:.2f})")

# Obter entry completo
entry = searcher.get_entry_by_id("2025-01-10T14-30-00")
print(entry)

# Entradas recentes
recent = searcher.get_recent_entries(limit=10)
```

### Indexação Programática

```python
from pathlib import Path
from local.search.indexer import EntryIndexer

# Criar indexer
indexer = EntryIndexer(Path.cwd() / ".diary")

# Indexar todas
count = indexer.index_all(force=False)
print(f"Indexed {count} new entries")

# Indexar uma específica
entry_file = Path(".diary/data/entries/2025-01-15T18-45-00.json")
indexer.index_entry(entry_file)

# Stats
stats = indexer.get_stats()
print(stats)
```

## Privacidade

- ✅ **100% local**: Nenhum dado sai da sua máquina
- ✅ **Sem API calls**: Modelo roda localmente
- ✅ **Dados anonimizados**: Usa `DataAnonymizer` antes de indexar
- ✅ **Exclude patterns**: Respeita `.diaryprivate` e manifest.yaml

## Roadmap

Features planejadas:

- [ ] Busca com filtros temporais (`--after`, `--before`)
- [ ] Busca fuzzy por autor/branch/tags
- [ ] Exportar resultados para JSON/CSV
- [ ] UI web para busca interativa
- [ ] Clustering de entradas similares
- [ ] Sugestões de "related entries"

## Próximos Passos

- Ver [AUTO_CAPTURE.md](./AUTO_CAPTURE.md) para configurar capturas automáticas
- Ver [ARCHITECTURE.md](./v2.md) para entender a arquitetura completa
- Ver [PLANEJAMENTO_PROXIMOS_SPRINTS.md](./PLANEJAMENTO_PROXIMOS_SPRINTS.md) para features futuras
