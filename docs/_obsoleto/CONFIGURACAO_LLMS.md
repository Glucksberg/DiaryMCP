# Configuração de LLMs para Análise

Este guia mostra como configurar LLMs (GPT-4o-mini via OpenAI ou OpenRouter) para análise inteligente de capturas.

## TL;DR - Configuração Rápida

```bash
# 1. Editar credenciais
nano .diary/config/credentials.yaml

# 2. Adicionar API key
llm:
  provider: 'openai'  # ou 'openrouter'
  model: 'gpt-4o-mini'
  openai_api_key: 'sk-proj-...'  # Sua chave aqui

# 3. Pronto! O orquestrador usará automaticamente
```

---

## Onde Configurar

### Arquivo de Credenciais

**Localização**: `.diary/config/credentials.yaml`

Este arquivo é criado automaticamente pelo `install.sh` a partir do template em `local/config/credentials.example.yaml`.

### Estrutura Completa

```yaml
# ═══════════════════════════════════════════════════════════════════
# DiaryMCP v2 - Configuração de Credenciais
# ═══════════════════════════════════════════════════════════════════

llm:
  # Provider: openai ou openrouter
  provider: 'openai'

  # Modelo (recomendado: gpt-4o-mini)
  model: 'gpt-4o-mini'

  # API Keys (preencha apenas a que você vai usar)
  openai_api_key: 'sk-proj-...'      # OpenAI direta
  openrouter_api_key: null           # OpenRouter (opcional)

  # Parâmetros opcionais
  temperature: 0.7
  max_tokens: 1500
```

---

## Opção 1: OpenAI Direta

### Vantagens
- ✅ Mais simples de configurar
- ✅ Latência mais baixa
- ✅ Controle direto de custos

### Como Obter API Key

1. Acesse: https://platform.openai.com/api-keys
2. Faça login ou crie uma conta
3. Clique em "Create new secret key"
4. Copie a chave (começa com `sk-proj-...`)

### Configuração

```yaml
llm:
  provider: 'openai'
  model: 'gpt-4o-mini'
  openai_api_key: 'sk-proj-YOUR_KEY_HERE'
```

### Modelos Disponíveis

| Modelo | Custo (1M tokens) | Velocidade | Qualidade | Recomendado |
|--------|-------------------|------------|-----------|-------------|
| `gpt-4o-mini` | $0.15 input / $0.60 output | ⚡⚡⚡ Muito rápido | ⭐⭐⭐⭐ Excelente | ✅ **SIM** |
| `gpt-4o` | $2.50 input / $10.00 output | ⚡⚡ Rápido | ⭐⭐⭐⭐⭐ Excepcional | Para casos complexos |
| `gpt-4-turbo` | $10.00 input / $30.00 output | ⚡ Normal | ⭐⭐⭐⭐⭐ Excepcional | Não recomendado (caro) |
| `gpt-3.5-turbo` | $0.50 input / $1.50 output | ⚡⚡⚡ Muito rápido | ⭐⭐⭐ Boa | Fallback econômico |

**Recomendação**: Use `gpt-4o-mini` - melhor custo-benefício para análise de código.

---

## Opção 2: OpenRouter

### Vantagens
- ✅ Acesso a múltiplos modelos (OpenAI, Anthropic, Google, etc.)
- ✅ Fallback automático se um modelo falhar
- ✅ Gerenciamento centralizado de créditos
- ✅ Suporte a modelos open source

### Como Obter API Key

1. Acesse: https://openrouter.ai/keys
2. Faça login com GitHub/Google
3. Clique em "Create Key"
4. Copie a chave (começa com `sk-or-v1-...`)

### Configuração

```yaml
llm:
  provider: 'openrouter'
  model: 'openai/gpt-4o-mini'  # Prefixo com provider
  openrouter_api_key: 'sk-or-v1-YOUR_KEY_HERE'
```

### Modelos Disponíveis via OpenRouter

| Modelo | Provider | Custo (1M tokens) | Qualidade |
|--------|----------|-------------------|-----------|
| `openai/gpt-4o-mini` | OpenAI | $0.15 / $0.60 | ⭐⭐⭐⭐ |
| `openai/gpt-4o` | OpenAI | $2.50 / $10.00 | ⭐⭐⭐⭐⭐ |
| `anthropic/claude-3-5-sonnet` | Anthropic | $3.00 / $15.00 | ⭐⭐⭐⭐⭐ |
| `anthropic/claude-3-haiku` | Anthropic | $0.25 / $1.25 | ⭐⭐⭐⭐ |
| `google/gemini-pro` | Google | Grátis (limite) | ⭐⭐⭐ |

**Nota**: Preços via OpenRouter podem ter uma pequena margem adicional.

---

## Usando Variáveis de Ambiente (Alternativa)

Em vez de editar `credentials.yaml`, você pode usar variáveis de ambiente:

```bash
# OpenAI direta
export OPENAI_API_KEY="sk-proj-..."

# OpenRouter
export OPENROUTER_API_KEY="sk-or-v1-..."

# Iniciar orquestrador
uvicorn cloud.orchestrator.api:app --reload
```

**Prioridade**: Variáveis de ambiente > `credentials.yaml`

---

## Como o LLM é Usado

### No Orquestrador Cloud

Quando uma captura é enviada ao orquestrador:

1. **Dispatcher** recebe a captura
2. **Agentes** analisam com LLM:
   - `CodeReviewerAgent`: Identifica code smells, bugs, melhorias
   - `StorytellerAgent`: Gera narrativas do progresso
   - `ArchitectAgent`: Analisa decisões arquiteturais
   - `ConnectorAgent`: Conecta com sessões anteriores
3. **Consensus** agrega as análises
4. **Resultado** é armazenado e retornado

### Configuração dos Agentes

Os agentes são inicializados automaticamente com a configuração de LLM:

```python
from cloud.config_loader import create_llm_client_from_config

# Cria cliente a partir de credentials.yaml
llm_client = create_llm_client_from_config()

# Agentes usam esse cliente
code_reviewer = CodeReviewerAgent(llm_client=llm_client)
storyteller = StorytellerAgent(llm_client=llm_client)
# ...
```

---

## Parâmetros Avançados

### Temperature

Controla a aleatoriedade das respostas:

```yaml
llm:
  temperature: 0.7  # Padrão
```

- `0.0`: Determinístico, sempre a mesma resposta
- `0.5`: Balanceado
- `0.7`: **Recomendado** - criativo mas consistente
- `1.0`: Muito criativo, pode ser inconsistente

**Para análise de código**: `0.5` a `0.7`

### Max Tokens

Limite de tokens na resposta:

```yaml
llm:
  max_tokens: 1500  # Padrão
```

- `500`: Respostas curtas, econômico
- `1500`: **Recomendado** - análises completas
- `4000`: Análises muito detalhadas, mais caro

---

## Estimativa de Custos

### Cenário Típico

- 10 capturas/dia
- ~2000 tokens por captura (input)
- ~500 tokens de resposta (output)

**Custo diário com gpt-4o-mini**:
- Input: 10 × 2000 / 1M × $0.15 = **$0.003/dia**
- Output: 10 × 500 / 1M × $0.60 = **$0.003/dia**
- **Total**: ~$0.006/dia = **$0.18/mês**

### Comparação de Modelos (10 capturas/dia)

| Modelo | Custo/Mês | Relação Custo/Qualidade |
|--------|-----------|-------------------------|
| gpt-4o-mini | $0.18 | ⭐⭐⭐⭐⭐ **Melhor** |
| gpt-4o | $3.00 | ⭐⭐⭐⭐ Bom (overkill) |
| gpt-3.5-turbo | $0.60 | ⭐⭐⭐ Ok |
| claude-3-haiku (OpenRouter) | $0.48 | ⭐⭐⭐⭐ Boa alternativa |

---

## Fallback Heurístico

Se nenhuma API key estiver configurada, os agentes usam **heurísticas simples**:

- Análise baseada em regras
- Sem custos
- Qualidade inferior

**Recomendado**: Configure ao menos gpt-4o-mini para análises de qualidade.

---

## Troubleshooting

### "No API key found for provider 'openai'"

**Solução**:
```bash
# Verificar se credentials.yaml existe
cat .diary/config/credentials.yaml

# Verificar se a chave está configurada
grep openai_api_key .diary/config/credentials.yaml

# Ou usar variável de ambiente
export OPENAI_API_KEY="sk-proj-..."
```

### "LLM call failed: Incorrect API key provided"

**Causas**:
- Chave inválida ou expirada
- Typo ao copiar a chave
- Chave revogada

**Solução**: Gerar nova chave em platform.openai.com

### "Rate limit exceeded"

**Causas**:
- Muitas requisições em curto período
- Tier gratuito da OpenAI

**Solução**:
- Adicionar créditos na conta OpenAI
- Aumentar intervalo entre capturas (daemon)
- Usar OpenRouter (rate limits mais generosos)

### "Model not found"

**Causas**:
- Nome do modelo incorreto
- Modelo não disponível via OpenRouter

**Solução**:
```yaml
# OpenAI direta
model: 'gpt-4o-mini'  # Sem prefixo

# OpenRouter
model: 'openai/gpt-4o-mini'  # Com prefixo do provider
```

---

## Verificação da Configuração

### Teste Rápido

```bash
# Testar configuração LLM
python3 << EOF
from cloud.config_loader import create_llm_client_from_config

client = create_llm_client_from_config()
if client:
    print("✅ LLM configurado corretamente")
    print(f"   Provider: {client.config.provider}")
    print(f"   Model: {client.config.model}")
else:
    print("❌ LLM não configurado")
EOF
```

### Teste com Chamada Real

```bash
python3 << 'EOF'
from cloud.config_loader import create_llm_client_from_config

client = create_llm_client_from_config()
if client:
    try:
        response = client.call(
            system_prompt="You are a helpful assistant.",
            user_message="Say hello in Portuguese.",
            max_tokens=50
        )
        print(f"✅ LLM respondeu: {response.content}")
        print(f"   Tokens usados: {response.tokens_used}")
    except Exception as e:
        print(f"❌ Erro ao chamar LLM: {e}")
else:
    print("❌ LLM não configurado")
EOF
```

**Nota**: Este teste fará uma chamada real à API e consumirá ~100 tokens (~$0.00015 com gpt-4o-mini).

---

## Melhores Práticas

1. **Use gpt-4o-mini por padrão** - melhor custo-benefício
2. **Configure rate limits** no manifest.yaml
3. **Monitore custos** no dashboard da OpenAI
4. **Use variáveis de ambiente em produção** - mais seguro
5. **Nunca commite credentials.yaml** - já está no .gitignore

---

## Próximos Passos

- ✅ Configurou LLM? Teste com uma captura: `.diary/capture.sh "test"`
- 📖 Ver como os agentes usam LLM: `docs/LLM_INTEGRATION.md`
- 🚀 Iniciar orquestrador: `uvicorn cloud.orchestrator.api:app --reload`

---

**Dúvidas?** Consulte a documentação completa em `docs/`
