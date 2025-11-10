# DiaryMCP v2 – Protocolo de Federação

## Objetivos

- Permitir múltiplos times compartilharem o orquestrador mantendo autonomia.
- Garantir que sessões sejam roteadas para agentes apropriados por escopo.
- Facilitar consenso distribuído tolerante a falhas parciais.

## Componentes

1. **Tenant Registry**: identifica organizações, times e permissões.
2. **Queue Manager**: filas segmentadas por tenant (Redis streams ou RabbitMQ).
3. **Agent Dispatcher**: instancia agentes por demanda considerando prioridade
   e limites de concorrência.
4. **Consensus Engine**: agrega resultados respeitando pesos por agente.

## Fluxo de Alto Nível

1. A captura chega com `tenant_id`, `team_id` e `session_hash`.
2. O `QueueManager` roteia para uma fila `capture.{tenant_id}`.
3. O `AgentDispatcher` consome eventos, aciona agentes necessários e aguarda
   respostas assíncronas.
4. O `ByzantineConsensus` consolida resultados quando quorum mínimo é atingido.
5. O `PersistenceLayer` salva dados e publica notificações (Telegram, webhooks).

## Consistência

- Modelo **eventual**: sessões ficam "pending" até fim do consenso.
- Re-processamento: é possível reenfileirar uma sessão para revisão manual.

## Segurança

- Tokens de API específicos por tenant.
- Assinaturas HMAC nos eventos de fila.
- Auditoria de agentes com métricas de confiança.
