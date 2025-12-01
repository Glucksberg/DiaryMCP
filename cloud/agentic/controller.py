"""
AgenticController - Loop principal do agente com raciocínio iterativo.

Implementa o padrão ReAct:
1. THOUGHT: LLM analisa contexto e decide se tem informação suficiente
2. ACTION: Se não, escolhe uma tool para buscar mais dados
3. OBSERVATION: Sistema executa tool e retorna resultado
4. REPEAT: Volta ao passo 1 até ter confiança ou atingir limite
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from shared.utils.logging import get_logger
from cloud.agentic.budget import AgentBudget, CircuitBreaker
from cloud.agentic.tools import ToolRegistry, ToolResult

logger = get_logger(__name__)


# Prompt de sistema para o agente
SYSTEM_PROMPT = """Você é um agente de IA do DiaryMCP que ajuda desenvolvedores a entender seu histórico de código.

## SUAS CAPACIDADES
Você tem acesso a ferramentas para buscar informações no histórico do projeto:
- search_semantic: Busca semântica por texto
- get_entry_detail: Detalhes de uma entrada específica
- list_recent: Lista entradas recentes
- filter_by_branch: Filtra por branch
- get_player_stats: Dados do jogador (XP, nível, mood)

## REGRAS DE DECISÃO

**BUSQUE MAIS INFORMAÇÃO quando:**
- A pergunta menciona algo ESPECÍFICO não encontrado no contexto atual
- Os resultados existentes têm baixa relevância (similarity < 50%)
- O usuário pede "mais detalhes" ou "explique melhor"
- Precisa de dados de uma branch/período específico

**RESPONDA DIRETAMENTE quando:**
- O contexto atual contém informação SUFICIENTE
- A pergunta é genérica ou conceitual
- Você já fez 3+ buscas e precisa dar uma resposta
- Alta confiança no que encontrou (similarity > 70%)

## FORMATO DE RESPOSTA

Sempre responda em JSON válido:

Se precisar buscar mais:
{
    "thought": "Seu raciocínio sobre o que ainda precisa",
    "action": "nome_da_tool",
    "params": {"param1": "valor1"}
}

Se puder responder:
{
    "thought": "Seu raciocínio sobre por que tem informação suficiente",
    "action": "respond",
    "params": {
        "message": "Sua resposta em Markdown para o usuário",
        "confidence": 0.85
    }
}

## IMPORTANTE
- SEMPRE inclua "thought" explicando seu raciocínio
- SEMPRE use "action": "respond" para finalizar - nunca responda texto livre
- Use Markdown na resposta final (negrito, listas, etc)
- Responda em português
- Seja conciso mas completo
"""


@dataclass
class AgentState:
    """Estado do agente durante uma execução."""

    query: str
    user_id: int
    context: Dict[str, Any] = field(default_factory=dict)
    tool_results: List[Dict[str, Any]] = field(default_factory=list)
    conversation_history: List[Dict[str, str]] = field(default_factory=list)
    final_response: Optional[str] = None
    final_confidence: float = 0.0


@dataclass
class AgentResponse:
    """Resposta final do agente."""

    message: str
    confidence: float
    steps_taken: int
    tools_used: List[str]
    context_summary: Dict[str, Any]
    success: bool
    error: Optional[str] = None


class AgenticController:
    """
    Controlador principal do loop agentic.

    Orquestra o ciclo de raciocínio do agente:
    1. Monta contexto inicial
    2. Loop de raciocínio (pensamento -> ação -> observação)
    3. Retorna resposta final
    """

    def __init__(
        self,
        diary_path: str | Path,
        user_id: int,
        budget: Optional[AgentBudget] = None,
        circuit_breaker: Optional[CircuitBreaker] = None
    ):
        self.diary_path = Path(diary_path)
        self.user_id = user_id
        self.budget = budget or AgentBudget()
        self.circuit_breaker = circuit_breaker or CircuitBreaker()
        self.tools = ToolRegistry(diary_path)

        # LLM client será importado sob demanda
        self._llm_client = None

    def _get_llm_client(self):
        """Obtém cliente LLM (lazy loading)."""
        if self._llm_client is None:
            from cloud.llm.client import LLMClient, LLMConfig

            # Carregar config do credentials.yaml se existir
            config_path = self.diary_path / "config" / "credentials.yaml"
            api_key = None
            model = "gpt-4o-mini"

            if config_path.exists():
                import yaml
                with open(config_path) as f:
                    creds = yaml.safe_load(f)
                    llm_config = creds.get("llm", {})
                    api_key = llm_config.get("openai_api_key")
                    if llm_config.get("model"):
                        model = llm_config.get("model")

            self._llm_client = LLMClient(LLMConfig(
                model=model,
                api_key=api_key,
                max_tokens=1500,
                temperature=0.3  # Mais determinístico para raciocínio
            ))

        return self._llm_client

    async def process(
        self,
        query: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> AgentResponse:
        """
        Processa uma pergunta com loop agentic.

        Args:
            query: Pergunta do usuário
            conversation_history: Histórico de conversas anteriores (opcional)

        Returns:
            AgentResponse com a resposta final e metadata
        """
        # Verificar circuit breaker
        if not self.circuit_breaker.can_execute():
            logger.warning("Circuit breaker aberto, retornando fallback")
            return AgentResponse(
                message=self.circuit_breaker.get_fallback_message(),
                confidence=0.0,
                steps_taken=0,
                tools_used=[],
                context_summary={},
                success=False,
                error="circuit_breaker_open"
            )

        # Inicializar estado
        state = AgentState(
            query=query,
            user_id=self.user_id,
            conversation_history=conversation_history or []
        )

        # Iniciar budget
        self.budget.start()

        try:
            # Fase 1: Buscar contexto inicial
            initial_context = await self._get_initial_context(query)
            state.context = initial_context

            # Fase 2: Loop de raciocínio
            while self.budget.can_continue():
                self.budget.increment_step()

                # Chamar LLM para raciocínio
                llm_response = await self._reason(state)

                if llm_response is None:
                    logger.error("LLM retornou resposta inválida")
                    break

                # Verificar se é resposta final
                if llm_response.get("action") == "respond":
                    state.final_response = llm_response["params"].get("message", "")
                    state.final_confidence = llm_response["params"].get("confidence", 0.8)
                    logger.info("Agente decidiu responder (confidence: %.2f)",
                              state.final_confidence)
                    break

                # Executar tool
                tool_name = llm_response.get("action", "")
                tool_params = llm_response.get("params", {})

                if tool_name:
                    result = self.tools.execute(tool_name, **tool_params)
                    self.budget.record_tool_call(tool_name, result.tokens_estimate)

                    # Adicionar resultado ao contexto
                    state.tool_results.append({
                        "tool": tool_name,
                        "params": tool_params,
                        "result": result.data if result.success else result.error,
                        "success": result.success
                    })

            # Fase 3: Montar resposta final
            if not state.final_response:
                # Forçar resposta se budget esgotou
                state.final_response = await self._force_response(state)
                state.final_confidence = 0.5

            # Registrar sucesso no circuit breaker
            self.circuit_breaker.record_success()

            return AgentResponse(
                message=state.final_response,
                confidence=state.final_confidence,
                steps_taken=self.budget.current_step,
                tools_used=[r["tool"] for r in state.tool_results],
                context_summary=self.budget.get_summary(),
                success=True
            )

        except Exception as e:
            logger.error("Erro no loop agentic: %s", e, exc_info=True)
            self.circuit_breaker.record_failure()

            return AgentResponse(
                message=f"Desculpe, ocorreu um erro: {str(e)[:100]}",
                confidence=0.0,
                steps_taken=self.budget.current_step,
                tools_used=[r["tool"] for r in state.tool_results],
                context_summary=self.budget.get_summary(),
                success=False,
                error=str(e)
            )

    async def _get_initial_context(self, query: str) -> Dict[str, Any]:
        """Busca contexto inicial (similar ao RAG atual)."""
        context = {}

        # Busca semântica inicial
        search_result = self.tools.execute("search_semantic", query=query, limit=5)
        if search_result.success:
            context["initial_search"] = search_result.data
            self.budget.record_tool_call("search_semantic", search_result.tokens_estimate)

        # Dados do jogador
        player_result = self.tools.execute("get_player_stats", user_id=self.user_id)
        if player_result.success:
            context["player"] = player_result.data

        return context

    async def _reason(self, state: AgentState) -> Optional[Dict[str, Any]]:
        """
        Chama o LLM para raciocínio.

        Monta o prompt com:
        - Contexto inicial
        - Resultados de tools anteriores
        - Histórico de conversação
        - Pergunta atual

        Retorna a decisão do LLM (action + params).
        """
        # Montar mensagens para o LLM
        messages = self._build_messages(state)

        try:
            client = self._get_llm_client()

            # Chamar LLM
            response = client.call(
                system_prompt=SYSTEM_PROMPT,
                user_message=messages,
                temperature=0.3
            )

            # Parsear resposta JSON
            content = response.content.strip()

            # Tentar extrair JSON de blocos de código
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            try:
                parsed = json.loads(content.strip())
                logger.info("LLM thought: %s", parsed.get("thought", "")[:100])
                logger.info("LLM action: %s", parsed.get("action", ""))
                return parsed
            except json.JSONDecodeError:
                logger.error("Resposta do LLM não é JSON válido: %s", content[:200])
                # Tentar extrair ação de texto livre
                if "respond" in content.lower():
                    return {
                        "thought": "Fallback: tentando responder",
                        "action": "respond",
                        "params": {"message": content, "confidence": 0.5}
                    }
                return None

        except Exception as e:
            logger.error("Erro ao chamar LLM: %s", e)
            return None

    def _build_messages(self, state: AgentState) -> str:
        """Constrói o prompt com todo o contexto."""
        parts = []

        # Contexto inicial
        if state.context.get("initial_search"):
            parts.append("## RESULTADOS DA BUSCA INICIAL\n")
            for i, r in enumerate(state.context["initial_search"][:5], 1):
                parts.append(f"{i}. [{r.get('timestamp', '')}] {r.get('message', '')}")
                parts.append(f"   Branch: {r.get('branch', 'N/A')} | Similarity: {r.get('similarity', 0)}%")
                if r.get('preview'):
                    parts.append(f"   Preview: {r.get('preview', '')[:150]}...")
                parts.append("")

        # Dados do jogador
        if state.context.get("player"):
            player = state.context["player"]
            parts.append("## ESTADO DO DESENVOLVEDOR")
            parts.append(f"- Nível: {player.get('level', 1)} | XP: {player.get('xp', 0)}")
            if player.get("last_mood"):
                parts.append(f"- Último mood: {player['last_mood'].get('mood', 'N/A')}")
            parts.append("")

        # Resultados de tools anteriores
        if state.tool_results:
            parts.append("## BUSCAS ADICIONAIS REALIZADAS\n")
            for i, tr in enumerate(state.tool_results, 1):
                parts.append(f"### Tool {i}: {tr['tool']}")
                parts.append(f"Parâmetros: {json.dumps(tr['params'], ensure_ascii=False)}")
                if tr['success']:
                    result_str = json.dumps(tr['result'], ensure_ascii=False, indent=2)
                    # Truncar se muito longo
                    if len(result_str) > 800:
                        result_str = result_str[:800] + "... [truncado]"
                    parts.append(f"Resultado:\n{result_str}")
                else:
                    parts.append(f"Erro: {tr['result']}")
                parts.append("")

        # Histórico de conversação
        if state.conversation_history:
            parts.append("## HISTÓRICO DA CONVERSA\n")
            for msg in state.conversation_history[-5:]:  # Últimas 5 mensagens
                role = "Usuário" if msg.get("role") == "user" else "Agente"
                parts.append(f"**{role}:** {msg.get('content', '')[:200]}")
            parts.append("")

        # Budget restante
        remaining = self.budget.get_remaining()
        parts.append(f"## RECURSOS RESTANTES")
        parts.append(f"- Steps: {remaining['steps_remaining']}")
        parts.append(f"- Tools: {remaining['tool_calls_remaining']}")
        parts.append("")

        # Pergunta atual
        parts.append("## PERGUNTA DO USUÁRIO")
        parts.append(state.query)
        parts.append("")

        parts.append("## SUA DECISÃO (responda em JSON)")

        return "\n".join(parts)

    async def _force_response(self, state: AgentState) -> str:
        """Força uma resposta quando o budget esgota."""
        # Tentar dar uma resposta com o que tem
        if state.tool_results:
            # Usar último resultado como base
            last_result = state.tool_results[-1]
            return (
                f"Baseado na minha busca, encontrei algumas informações sobre "
                f"'{state.query}'. Os resultados mais relevantes estão relacionados "
                f"a: {json.dumps(last_result.get('result', {}), ensure_ascii=False)[:300]}...\n\n"
                f"Se precisar de mais detalhes, por favor refine sua pergunta."
            )

        if state.context.get("initial_search"):
            results = state.context["initial_search"]
            if results:
                msgs = [r.get("message", "") for r in results[:3]]
                return (
                    f"Encontrei algumas entradas relacionadas a '{state.query}':\n\n"
                    + "\n".join(f"- {m}" for m in msgs if m) +
                    "\n\nUse /search para explorar mais detalhes."
                )

        return (
            f"Não encontrei informações suficientes sobre '{state.query}'. "
            "Tente reformular sua pergunta ou use /search para uma busca mais específica."
        )
