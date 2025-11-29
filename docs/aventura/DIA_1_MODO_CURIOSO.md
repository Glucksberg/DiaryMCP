# 🎮 DiaryMCP: A Jornada do Desenvolvedor Consciente

---

## 📜 PRÓLOGO: O DESPERTAR

Você acabou de instalar o **DiaryMCP**, um assistente que observa, aprende e evolui com você. Cada commit que você faz, cada linha que escreve, cada teste que roda - tudo é capturado, analisado por 4 agentes especializados, e transformado em conhecimento.

Mas há um segredo: o sistema pode ir **além do código**. Pode entender **você** - seus desafios, seu humor, seus padrões de trabalho.

---

## 🌅 DIA 1 - PRIMEIRA CAPTURA

Você fez seus primeiros commits. O sistema está rodando silenciosamente. Os hooks git estão ativos. As análises estão sendo processadas no cloud.

**Seu primeiro objetivo:** Ver o que o sistema capturou.

```bash
# No seu terminal
ls .diary/data/entries/
# Você verá: 2025-11-29T15-05-45.json, 2025-11-29T15-03-42.json...
```

---

## 🔍 ESCOLHA 1: Como você quer explorar suas primeiras capturas?

**[A] Modo Curioso - "Quero ver os dados crus"** ✅ ESCOLHIDO
- Abrir os JSON manualmente
- Entender a estrutura completa
- Ver todos os campos capturados (git_info, file_changes, todos, processos)
- **Vantagem:** Conhecimento profundo da estrutura
- **Tempo:** 15-20 minutos de exploração

**[B] Modo Prático - "Quero buscar algo específico"**
- Usar busca semântica já no primeiro dia
- Fazer query: "what did I change in the indexer?"
- Ver o poder da busca em ação
- **Vantagem:** Resultado imediato, aprende fazendo
- **Tempo:** 5 minutos

---

## 📖 EXPLORANDO A ESTRUTURA (Modo A - Curioso)

### Onde os dados estão?

```
.diary/
├── cache/
│   ├── last_capture.json         ← Última captura (fácil de acessar)
│   └── last_capture_raw.json     ← Versão antes da anonimização
├── data/
│   └── entries/
│       ├── 2025-11-29T15-05-45.json  ← Capturas históricas
│       ├── 2025-11-29T15-03-42.json
│       └── ...
└── search/
    ├── entries.db                ← Índice SQLite
    ├── faiss.index               ← Índice vetorial
    └── metadata.pkl              ← Metadados de busca
```

### 🔬 Anatomia de uma Captura

Cada arquivo JSON contém:

#### 1. **Metadados**
```json
{
  "session_hash": "205af00309985c12",
  "metadata": {
    "captured_at": "2025-11-29T15:17:07",
    "diary_version": "2.1.0"
  }
}
```

#### 2. **Git Info**
```json
{
  "git": {
    "branch": "v2",
    "commit_hash": "a02fa80abc123...",
    "message": "fix: correct .gitignore format...",
    "is_dirty": false,
    "files_changed": 1
  }
}
```

#### 3. **Environment**
```json
{
  "environment": {
    "user": "root",
    "hostname": "codespace-abc",
    "project_type": "python",
    "python_version": "3.12.0"
  }
}
```

#### 4. **Files (Mudanças)**
```json
{
  "files": [
    {
      "path": ".gitignore",
      "change_type": "modified",
      "lines_added": 12,
      "lines_deleted": 4,
      "diff_preview": "+# Capturas locais..."
    }
  ]
}
```

#### 5. **TODOs**
```json
{
  "todos": [
    {
      "text": "TODO: Implement sync with polling",
      "file": "local/scripts/sync-cloud-analysis.sh",
      "line": 42,
      "priority": "medium"
    }
  ]
}
```

#### 6. **Performance**
```json
{
  "performance": {
    "total_seconds": 0.234,
    "collection_seconds": 0.156,
    "anonymization_seconds": 0.078
  }
}
```

---

## 🎯 MISSÃO DO DIA 1

### Como explorar agora:

**1. Ver a última captura:**
```bash
cat .diary/cache/last_capture.json | python3 -m json.tool | less
```

**2. Contar quantas capturas você tem:**
```bash
ls -1 .diary/data/entries/*.json | wc -l
```

**3. Ver quais arquivos você mais mudou hoje:**
```bash
python3 << 'EOF'
import json
from pathlib import Path
from collections import Counter

entries = Path('.diary/data/entries').glob('*.json')
file_counts = Counter()

for entry_file in entries:
    with open(entry_file) as f:
        data = json.load(f)
    for file_change in data.get('files', []):
        file_counts[file_change['path']] += 1

print("📊 Top 10 arquivos mais modificados:")
for path, count in file_counts.most_common(10):
    print(f"  {count:3}x  {path}")
EOF
```

---

## 🎮 PRÓXIMA ESCOLHA (Aguardando jogador...)

Agora que você entende **O QUE** é capturado, chegou a hora de ver **AS ANÁLISES**.

Lembra que cada captura é enviada para o cloud? Lá, 4 agentes analisam:
- **Architect**: Vê padrões arquiteturais
- **Code Reviewer**: Busca bugs, code smells
- **Storyteller**: Cria narrativas do seu progresso
- **Connector**: Liga commits passados com o atual

### 🔮 ESCOLHA 2: Como você quer acessar as análises cloud?

**[A] Via API diretamente**
- Usar curl para pegar `/sessions/{hash}`
- Ver JSON cru das 4 análises + consenso
- Entender a estrutura completa
- **Tempo:** 10 minutos

**[B] Via Bot Telegram (se estiver configurado)**
- Pedir ao bot: `/analysis {hash}`
- Receber narrativa formatada
- Mais amigável e visual
- **Tempo:** 2 minutos

---

## 💡 DESCOBERTA DESBLOQUEADA

Você aprendeu:
- ✅ Onde os dados são salvos
- ✅ Estrutura completa de uma captura
- ✅ Como explorar capturas manualmente
- ✅ Scripts Python para análise de padrões

**XP Ganho:** +50 Conhecimento
**Próximo objetivo:** Entender as análises dos 4 agentes

---

## 🚀 IDEIAS FUTURAS (Spoilers!)

Mais adiante nesta jornada, você vai descobrir:

1. **Diário Pessoal via Telegram**
   - Registrar humor, desafios mentais
   - Correlacionar com produtividade
   - Análise semântica integrada

2. **Padrões de Trabalho**
   - Em que horário você comita mais?
   - Quais dias você faz mais refactoring?
   - Correlação entre testes e bugs

3. **Insights Cross-Session**
   - Ver como suas ideias evoluem ao longo dos dias
   - Rastrear decisões arquiteturais
   - Histórico de aprendizado

---

**Status:** Salvando progresso... ✅

*Continue quando voltar! O arquivo estará em `docs/aventura/DIA_1_MODO_CURIOSO.md`*
