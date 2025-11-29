# DiaryMCP - Instalação Rápida

## Requisitos
- Python 3.11+
- Git (para auto-capture)

---

## 🚀 Instalação Automática (Recomendado)

**Instala tudo e configura API keys de uma vez:**

```bash
cd /caminho/do/seu/projeto
./install-complete.sh
```

O script irá:
1. ✅ Verificar Python
2. ✅ Instalar dependências
3. ✅ Instalar DiaryMCP no projeto
4. ✅ Configurar suas API keys (OpenAI ou OpenRouter)
5. ✅ Testar instalação
6. ✅ Mostrar próximos passos

### Configurar Keys Direto no Script (Opcional)

Edite o script antes de executar:

```bash
nano install-complete.sh
```

Defina no topo:
```bash
OPENAI_KEY="sk-proj-YOUR_KEY_HERE"
PROVIDER="openai"
MODEL="gpt-5-mini"
```

Ou use variáveis de ambiente:
```bash
export OPENAI_API_KEY="sk-proj-..."
./install-complete.sh
```

---

## 📋 Instalação Manual

Se preferir controle total sobre cada passo:

### 1. Instalar dependências
```bash
pip install -r requirements.txt
```

### 2. Instalar em um projeto
```bash
cd /caminho/do/seu/projeto
/caminho/para/local/install.sh
```

### 3. Configurar API keys
```bash
nano .diary/config/credentials.yaml
```

Adicione:
```yaml
llm:
  provider: 'openai'
  model: 'gpt-5-mini'
  openai_api_key: 'sk-proj-YOUR_KEY_HERE'
```

### 4. Usar
```bash
# Auto-capture via git hooks (automático)
git commit -m "test"

# Busca semântica
.diary/search.sh --index
.diary/search.sh "sua query"

# Daemon (opcional)
.diary/daemon.sh start
```

---

## 🔑 Obter API Keys

### OpenAI (Recomendado)
1. Acesse: https://platform.openai.com/api-keys
2. Crie uma nova chave secreta
3. Copie a chave (começa com `sk-proj-...`)

**Custo**: ~$0.45/mês com gpt-5-mini (10 capturas/dia)

### OpenRouter (Alternativa)
1. Acesse: https://openrouter.ai/keys
2. Faça login e crie uma chave
3. Copie a chave (começa com `sk-or-v1-...`)

**Vantagem**: Acesso a OpenAI, Anthropic, Google, etc.

---

## 📖 Próximos Passos

Após instalação:

1. Fazer commit de teste: `git commit -m "test"`
2. Verificar capturas: `ls .diary/data/entries/`
3. Indexar: `.diary/search.sh --index`
4. Buscar: `.diary/search.sh "authentication"`

---

Para documentação completa, veja: https://github.com/seu-repo/DiaryMCP
