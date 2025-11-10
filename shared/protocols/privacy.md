# DiaryMCP v2 – Protocolo de Privacidade

## Princípios

- **Minimização**: coletamos apenas o necessário para análise técnica.
- **Controle local**: o agente local anonimiza dados sensíveis antes do envio.
- **Criptografia**: todos os payloads devem ser assinados e, quando possível,
  criptografados com chaves simétricas armazenadas pelo usuário.
- **Observabilidade transparente**: logs nunca armazenam conteúdo de código ou
  dados sensíveis, apenas metadados agregados.

## Processo

1. O `ContextCollector` identifica arquivos, metadados e alterações relevantes.
2. O `DataAnonymizer` aplica regras informadas em `.diary/.diaryprivate` para
   eliminar PII, segredos e dados configuráveis.
3. O payload é assinado com `shared.utils.crypto.sign_payload` e enviado via
   HTTPS ao orquestrador.
4. No backend, o payload é validado (`shared.utils.validators.validate_context`).
5. Dados persistidos recebem `data_classification` (public/internal/restricted).

## Configurações Sensíveis

- `local/config/.diary.yaml`: define exclusões e profundidade de coleta.
- `local/config/credentials.enc`: chaves OpenAI, Telegram, Pinecone.
- `shared/utils/crypto.py`: funções de geração e rotação de chaves.

## Política de Retenção

- **Sessões brutas**: 30 dias (configurável).
- **Resultados agregados**: 180 dias.
- **Logs**: 14 dias.

## Direitos do Usuário

- Solicitar remoção (`DELETE /sessions/{session_hash}` – a implementar).
- Exportar dados (`GET /sessions?format=zip` – a implementar).
