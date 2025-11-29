# ⚡ Quick Resume - Volte à Aventura

## 📍 Onde Você Parou

**Status:** Dia 1 - Modo Curioso (Explorando estrutura de dados)

**Última escolha feita:** [A] Modo Curioso ✅

**Próxima decisão:** Escolha 2 - Como acessar análises cloud

---

## 🎯 Próximos Passos

### Opção 1: Continuar a Aventura RPG

Escolha como quer ver as análises dos 4 agentes:

**[A] Via API diretamente**
```bash
# Pegar último session_hash
SESSION_HASH=$(cat .diary/cache/last_capture.json | python3 -c "import sys, json; print(json.load(sys.stdin)['session_hash'])")

# Ver análises no cloud
curl http://localhost:8000/sessions/$SESSION_HASH | python3 -m json.tool
```

**[B] Via Bot Telegram** (se configurado)
```
1. Abrir Telegram
2. Buscar @DiaryMCPBot
3. Enviar: /analysis
4. Bot responde com narrativa formatada
```

### Opção 2: Explorar por Conta

**Ver estrutura de captura:**
```bash
cat .diary/cache/last_capture.json | python3 -m json.tool | less
```

**Script para análise de padrões:**
```python
import json
from pathlib import Path
from collections import Counter

# Arquivos mais modificados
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
```

**Primeira busca semântica:**
```bash
cd /root/DiaryMCP
.diary/search.sh "gitignore changes"
```

---

## 📚 Arquivos da Aventura

1. **[README.md](./README.md)** - Mapa completo da jornada
2. **[DIA_1_MODO_CURIOSO.md](./DIA_1_MODO_CURIOSO.md)** - Onde você está agora
3. **[FUTURO_DIARIO_PESSOAL.md](./FUTURO_DIARIO_PESSOAL.md)** - Spoilers das features futuras!

---

## 🎮 Comandos Úteis

### Ver capturas
```bash
# Quantas capturas você tem
ls -1 .diary/data/entries/*.json | wc -l

# Ver última captura (formatado)
cat .diary/cache/last_capture.json | python3 -m json.tool | head -50
```

### Verificar sistema
```bash
# Auto-capture funcionando?
cat .diary/cache/last_capture.json | python3 -c "import sys, json; d=json.load(sys.stdin); print(f\"Última captura: {d['metadata']['captured_at']}\")"

# Busca semântica indexada?
ls -lh .diary/search/
```

### Cloud análises
```bash
# Cloud está online?
curl -s http://localhost:8000/health | python3 -m json.tool

# Quantas sessões no cloud?
curl -s http://localhost:8000/sessions | python3 -c "import sys, json; print(f\"{len(json.load(sys.stdin))} sessões\")"
```

---

## 🚀 Modo Speed Run

Se quiser pular a aventura e ir direto ao ponto:

1. **Faça um commit qualquer:**
   ```bash
   echo "test" > test.txt
   git add test.txt
   git commit -m "test: exploring DiaryMCP"
   ```

2. **Veja a captura:**
   ```bash
   cat .diary/cache/last_capture.json | python3 -m json.tool
   ```

3. **Aguarde 30s e busque a análise:**
   ```bash
   SESSION_HASH=$(cat .diary/cache/last_capture.json | python3 -c "import sys, json; print(json.load(sys.stdin)['session_hash'])")
   sleep 30
   curl http://localhost:8000/sessions/$SESSION_HASH | python3 -m json.tool
   ```

4. **Use a busca:**
   ```bash
   .diary/search.sh "what did I just commit?"
   ```

---

## 💡 Dicas

- 📖 Leia `DIA_1_MODO_CURIOSO.md` para contexto completo
- 🎯 Faça as escolhas [A] ou [B] para continuar a narrativa
- 🔮 `FUTURO_DIARIO_PESSOAL.md` tem ideias incríveis sobre integrar humor/desafios mentais
- 🎮 Não há pressa! A aventura continua no seu ritmo

---

## 🆘 Problemas?

**Cloud não responde:**
```bash
# Verificar se está rodando
curl http://localhost:8000/health

# Se não estiver, iniciar (se configurado)
# cd cloud && uvicorn app:app
```

**Busca não funciona:**
```bash
# Reindexar
.diary/search.sh --reindex
```

**Capturas não aparecem:**
```bash
# Verificar hooks
ls -la .git/hooks/post-commit
```

---

**Última atualização:** 2025-11-29 15:17
**Próxima missão:** Escolha 2 - Acessar análises cloud

**Boa sorte, desenvolvedor consciente! 🚀**
