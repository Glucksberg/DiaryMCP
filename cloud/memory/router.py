"""Agent router for selecting the best agent based on query content."""

from __future__ import annotations

from typing import Dict, List, Tuple


class AgentRouter:
    """Routes queries to the most appropriate agent based on keywords."""

    # Keywords that indicate which agent should handle the query
    AGENT_KEYWORDS: Dict[str, List[str]] = {
        "analyst": [
            # Bugs and problems
            "bug", "erro", "error", "problema", "issue", "falha", "crash",
            "quebr", "fail", "broken", "nao funciona", "not working",
            # Debugging
            "debug", "depurar", "investigar", "traceback", "exception",
            "stack", "log", "diagnostico",
            # Fixing
            "fix", "corrigir", "resolver", "consertar", "arrumar",
            "solucao", "solution",
        ],
        "architect": [
            # Architecture
            "arquitetura", "architecture", "design", "estrutura", "structure",
            "organiz", "modular",
            # Patterns and practices
            "pattern", "padrao", "pratica", "practice", "principio", "solid",
            "clean code", "refactor", "refatorar",
            # Scale and performance
            "escala", "scale", "performance", "otimiz", "optim",
            "cache", "banco", "database", "api",
            # Planning
            "planejar", "plan", "estrategia", "strategy", "roadmap",
        ],
        "mentor": [
            # Learning
            "aprender", "learn", "estudar", "study", "entender", "understand",
            "como", "how", "porque", "why", "explica", "explain",
            # Advice
            "dica", "tip", "conselho", "advice", "sugest", "recomen",
            # Growth
            "melhorar", "improve", "evoluir", "crescer", "grow",
            "carreira", "career", "skill",
            # Help
            "ajuda", "help", "orienta", "guia", "guide",
        ],
        "storyteller": [
            # History
            "historia", "history", "quando", "when", "passado", "past",
            "antes", "antes", "ultimo", "last", "anterior", "previous",
            # Timeline
            "timeline", "cronolog", "sequencia", "ordem",
            # Progress
            "progresso", "progress", "jornada", "journey", "evolucao",
            "mudanca", "change", "versao", "version",
            # Summary
            "resumo", "summary", "resumir", "recap", "overview",
            "contexto", "context", "situacao",
        ],
    }

    def select_agent(self, query: str) -> str:
        """Select the most appropriate agent for a query.

        Args:
            query: User's question text

        Returns:
            Agent type (analyst, architect, mentor, or storyteller)
        """
        query_lower = query.lower()

        # Score each agent based on keyword matches
        scores: Dict[str, int] = {}
        for agent, keywords in self.AGENT_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in query_lower)
            scores[agent] = score

        # Find best match
        best_agent, best_score = max(scores.items(), key=lambda x: x[1])

        # If no keywords matched, default to mentor
        if best_score == 0:
            return "mentor"

        return best_agent

    def select_agent_with_confidence(self, query: str) -> Tuple[str, float]:
        """Select agent and return confidence score.

        Args:
            query: User's question text

        Returns:
            Tuple of (agent_type, confidence_score)
        """
        query_lower = query.lower()

        scores: Dict[str, int] = {}
        for agent, keywords in self.AGENT_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in query_lower)
            scores[agent] = score

        total_score = sum(scores.values())
        best_agent, best_score = max(scores.items(), key=lambda x: x[1])

        # Calculate confidence
        if total_score == 0:
            return "mentor", 0.5  # Default with low confidence

        confidence = best_score / total_score
        return best_agent, confidence

    def get_all_agents(self) -> List[str]:
        """Get list of all available agents.

        Returns:
            List of agent type names
        """
        return list(self.AGENT_KEYWORDS.keys())

    def explain_selection(self, query: str) -> str:
        """Explain why an agent was selected.

        Args:
            query: User's question text

        Returns:
            Explanation string
        """
        query_lower = query.lower()
        agent, confidence = self.select_agent_with_confidence(query)

        matched_keywords = []
        for kw in self.AGENT_KEYWORDS.get(agent, []):
            if kw in query_lower:
                matched_keywords.append(kw)

        if not matched_keywords:
            return f"Agente '{agent}' selecionado por padrao (nenhum keyword detectado)"

        return (
            f"Agente '{agent}' selecionado (confianca: {confidence:.0%}) "
            f"baseado em: {', '.join(matched_keywords[:5])}"
        )
