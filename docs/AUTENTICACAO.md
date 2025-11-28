# Autenticação DiaryMCP

## API Key

O DiaryMCP suporta autenticação via API key para proteger os endpoints.

### Configuração

1. **Definir a API key** no servidor:
```bash
export DIARYMCP_API_KEY="your-secret-api-key-here"
```

2. **Habilitar/desabilitar autenticação**:
```bash
# Habilitar (padrão em produção)
export DIARYMCP_REQUIRE_AUTH=true

# Desabilitar (apenas desenvolvimento)
export DIARYMCP_REQUIRE_AUTH=false
```

### Uso

Incluir a API key no header `Authorization`:

```bash
curl -X POST https://api.example.com/captures \
  -H "Authorization: Bearer your-secret-api-key-here" \
  -H "Content-Type: application/json" \
  -d @capture.json
```

```python
from local.agent.uploader import CloudUploader

uploader = CloudUploader(
    api_url="https://api.example.com",
    api_key="your-secret-api-key-here"
)

result = uploader.upload(payload)
```

### Endpoints Públicos

Os seguintes endpoints **não** requerem autenticação:

- `/health` - Health check
- `/docs` - Documentação da API (OpenAPI)
- `/redoc` - Documentação alternativa
- `/openapi.json` - Schema OpenAPI

### Assinatura de Payload (Opcional)

Para segurança adicional, você pode assinar payloads usando HMAC-SHA256:

```python
from local.agent.uploader import CloudUploader

# Secret compartilhado entre client e server
signing_secret = b"your-shared-secret"

uploader = CloudUploader(
    api_url="https://api.example.com",
    api_key="your-api-key",
    signing_secret=signing_secret
)

# O uploader automaticamente adiciona X-Diary-Signature header
result = uploader.upload(payload)
```

No servidor, você pode verificar a assinatura:

```python
from shared.utils import verify_signature

# Payload recebido
payload = request.json()
signature = request.headers.get("X-Diary-Signature")

if verify_signature(payload, signature, signing_secret):
    # Payload válido
    process_capture(payload)
else:
    # Assinatura inválida
    raise HTTPException(status_code=403, detail="Invalid signature")
```

## Segurança em Produção

Para produção, siga estas práticas:

1. ✅ **Sempre** habilite `DIARYMCP_REQUIRE_AUTH=true`
2. ✅ Use API keys **fortes e aleatórias** (mínimo 32 caracteres)
3. ✅ Use **HTTPS** (TLS/SSL) para todas as conexões
4. ✅ **Rotacione** as API keys periodicamente
5. ✅ Use **assinaturas de payload** para integridade adicional
6. ✅ Configure **rate limiting** no proxy reverso (nginx/traefik)
7. ✅ **Monitore** tentativas de autenticação falhadas

### Gerando API Key Segura

```bash
# Linux/Mac
openssl rand -hex 32

# Python
python -c "import secrets; print(secrets.token_hex(32))"
```

### Exemplo Completo

```bash
# Gerar API key
export DIARYMCP_API_KEY=$(openssl rand -hex 32)

# Configurar ambiente
export DIARYMCP_REQUIRE_AUTH=true
export DIARYMCP_DB_PATH=/var/lib/diarymcp/db.sqlite

# Iniciar servidor
uvicorn cloud.orchestrator.api:app --host 0.0.0.0 --port 8000
```

## Troubleshooting

### 401 Unauthorized

```json
{
  "detail": "Missing Authorization header"
}
```

**Solução**: Adicione o header `Authorization: Bearer <token>`

### 403 Forbidden

```json
{
  "detail": "Invalid API key"
}
```

**Solução**: Verifique se a API key está correta e corresponde ao valor de `DIARYMCP_API_KEY` no servidor

### Avisos no Log

```
WARNING: DIARYMCP_API_KEY not set. API will accept all requests.
```

**Solução**: Configure `DIARYMCP_API_KEY` antes de iniciar o servidor em produção
