# Integração com LLMs

O DiaryMCP v2 suporta análise inteligente usando Large Language Models (LLMs).

## Configuração Rápida

### 1. Instalar Dependências

```bash
pip install openai>=1.3.0 tenacity>=8.2.0
```

### 2. Configurar API Key

```bash
export OPENAI_API_KEY="sk-your-api-key-here"
```

### 3. Iniciar Orquestrador

```bash
uvicorn cloud.orchestrator.api:app --reload
```

Os agentes automaticamente usarão LLMs se a `OPENAI_API_KEY` estiver configurada.

## Como Funciona

### Agentes com LLM

Quando `OPENAI_API_KEY` está configurada, cada agente usa LLMs para análise:

1. **Architect Agent** - Identifica decisões arquiteturais, trade-offs, riscos
2. **Code Reviewer** - Analisa qualidade de código, bugs potenciais, débito técnico
3. **Storyteller** - Gera narrativas técnicas e pessoais sobre a sessão
4. **Connector** - Identifica padrões, hotspots, oportunidades de aprendizado

### Fallback Automático

Se o LLM falhar (quota excedida, timeout, etc.), o sistema **automaticamente** faz fallback para heurísticas:

```python
logger.warning("LLM failed, falling back to heuristics")
return self._heuristic_analyze(context)
```

Isso garante que o sistema **sempre funciona**, mesmo sem LLMs.

## Modelos Suportados

### OpenAI (Padrão)

- `gpt-3.5-turbo` (padrão) - Rápido e barato
- `gpt-4` - Mais inteligente mas mais caro
- `gpt-4-turbo` - Balanço entre custo e qualidade

Para mudar o modelo:

```python
from cloud.llm import LLMClient, LLMConfig

config = LLMConfig(model="gpt-4", temperature=0.7)
client = LLMClient(config)
```

## Custos Estimados

Baseado em preços da OpenAI (2024):

| Modelo | Custo/1K tokens (input) | Custo/1K tokens (output) | Custo/sessão* |
|--------|------------------------|--------------------------|---------------|
| gpt-3.5-turbo | $0.0005 | $0.0015 | ~$0.01 |
| gpt-4 | $0.03 | $0.06 | ~$0.20 |
| gpt-4-turbo | $0.01 | $0.03 | ~$0.08 |

*Estimativa para 4 agentes processando ~2K tokens de contexto e gerando ~1K tokens cada

## Modo Híbrido

Por padrão, o sistema usa **modo híbrido**:
- Se OPENAI_API_KEY existe → usa LLM
- Se não existe ou falha → usa heurísticas

Para forçar apenas heurísticas:

```python
from cloud.agents import ArchitectAgent

agent = ArchitectAgent(use_llm=False)
```

## Retry e Error Handling

O cliente LLM usa `tenacity` para retry automático:

```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
def call(self, ...):
    # Tenta até 3 vezes com backoff exponencial
    ...
```

Configuração de retry:

```python
from cloud.llm import LLMConfig

config = LLMConfig(
    model="gpt-3.5-turbo",
    max_retries=3,  # Número de tentativas
    temperature=0.7,
    max_tokens=1500
)
```

## Logs

O sistema loga todas as interações com LLMs:

```
INFO: Agent architect initialized with LLM support
DEBUG: Agent architect: Running LLM analysis
INFO: LLM call successful: tokens=1234, finish_reason=stop
INFO: Agent architect: LLM analysis complete, confidence=0.85
```

Para debugging detalhado:

```python
import logging
logging.getLogger("cloud.llm").setLevel(logging.DEBUG)
```

## Prompts Personalizados

Para customizar prompts de agentes, edite:

```
cloud/llm/prompts.py
```

Exemplo:

```python
ARCHITECT_PROMPT = """You are a senior software architect...

Your specific instructions here...

Return JSON with this structure:
{
    "decisions": [...],
    ...
}
"""
```

## Best Practices

### 1. Use Rate Limiting

Configure rate limit no OpenAI dashboard para evitar custos inesperados.

### 2. Cache Responses (Futuro)

Para reduzir custos, considere cachear análises de sessões similares.

### 3. Monitore Tokens

```python
response = llm_client.call(...)
logger.info("Tokens used: %d", response.tokens_used)
```

### 4. Use Temperature Apropriada

- `0.3-0.5`: Para análises determinísticas, factuais
- `0.7-0.9`: Para narrativas criativas
- `1.0+`: Para brainstorming (não recomendado para produção)

## Troubleshooting

### "openai library not installed"

```bash
pip install openai>=1.3.0
```

### "OPENAI_API_KEY not set. LLM calls will fail."

```bash
export OPENAI_API_KEY="sk-..."
```

### "Rate limit exceeded"

Aguarde alguns segundos e tente novamente. O sistema faz retry automático.

### "Invalid API key"

Verifique se a chave começa com `sk-` e está correta:

```bash
echo $OPENAI_API_KEY
```

## Extensão para Outros Providers

Para adicionar suporte a Anthropic Claude, Azure OpenAI, etc:

1. Implemente método em `LLMClient`:

```python
def _call_anthropic(self, system_prompt, user_message, temp, max_tokens):
    # Implementação para Anthropic
    ...
```

2. Atualize `LLMConfig`:

```python
config = LLMConfig(
    provider="anthropic",
    model="claude-3-opus",
    api_key=os.environ.get("ANTHROPIC_API_KEY")
)
```

3. Adicione lógica em `call()`:

```python
if self.config.provider == "anthropic":
    return self._call_anthropic(...)
```

## Exemplo Completo

```python
from cloud.orchestrator.api import context
from cloud.orchestrator.queue import CaptureJob

# Coletar contexto
from local.agent.collector import ContextCollector
collector = ContextCollector(".")
context_data = collector.collect_full_context()

# Processar com LLMs
job = CaptureJob(payload=context_data)
result = await context.dispatcher.process_capture(job)

# Ver análise
print(f"Agents used: {result['agents']}")
print(f"Consensus: {result['consensus']}")
```

## Roadmap

- [ ] Suporte para Anthropic Claude
- [ ] Suporte para Azure OpenAI
- [ ] Cache de respostas para reduzir custos
- [ ] Validação tripla (múltiplas chamadas com variações)
- [ ] Embeddings para busca semântica
- [ ] Fine-tuning de modelos customizados
