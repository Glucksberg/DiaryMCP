"""Context builder for assembling prompts with historical context."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from .retriever import MemoryContext, SessionMatch, PlayerData


# Agent personas for conversational mode
AGENT_PERSONAS = {
    "analyst": {
        "name": "Code Analyst",
        "emoji": "🔍",
        "style": "tecnico e analitico, focado em bugs, problemas e solucoes praticas",
        "focus": "identificar problemas, debugar, e sugerir correcoes",
    },
    "architect": {
        "name": "Software Architect",
        "emoji": "🏗️",
        "style": "estrategico e visionario, focado em arquitetura e design patterns",
        "focus": "estrutura do codigo, patterns, escalabilidade e boas praticas",
    },
    "mentor": {
        "name": "Dev Mentor",
        "emoji": "🎓",
        "style": "encorajador e didatico, focado em aprendizado e crescimento",
        "focus": "ensinar, dar dicas, e ajudar o desenvolvedor a evoluir",
    },
    "storyteller": {
        "name": "Project Storyteller",
        "emoji": "📖",
        "style": "narrativo e contextual, focado na historia e progresso do projeto",
        "focus": "contar a jornada, resumir progresso, e conectar eventos",
    },
}


class ContextBuilder:
    """Builds enriched prompts with historical context for agents."""

    def build_prompt(
        self,
        query: str,
        memory: MemoryContext,
        agent_type: str,
    ) -> str:
        """Build an enriched prompt with historical context.

        Args:
            query: User's question
            memory: Memory context from retriever
            agent_type: Type of agent (analyst, architect, mentor, storyteller)

        Returns:
            Complete prompt with context for the LLM
        """
        sections = []

        # Agent persona
        persona = AGENT_PERSONAS.get(agent_type, AGENT_PERSONAS["mentor"])
        sections.append(self._format_persona_section(persona))

        # Player data (if available)
        if memory.player:
            sections.append(self._format_player_section(memory.player))

        # Relevant sessions from semantic search
        if memory.sessions:
            sections.append(self._format_sessions_section(memory.sessions))

        # Recent chats (if available)
        if memory.recent_chats:
            sections.append(self._format_chats_section(memory.recent_chats))

        # Assemble final prompt
        context = "\n\n".join(sections)

        prompt = f"""{context}

## Pergunta do Desenvolvedor
{query}

## Instrucoes
Responda como o {persona['name']} ({persona['emoji']}), com estilo {persona['style']}.
Seu foco principal e: {persona['focus']}.

- Use o contexto historico acima para dar uma resposta personalizada
- Se nao houver informacao suficiente, seja honesto sobre isso
- Mantenha a resposta concisa mas util (max 500 palavras)
- Use formatacao Markdown para melhor legibilidade
- Responda em portugues"""

        return prompt

    def _format_persona_section(self, persona: dict) -> str:
        """Format agent persona section."""
        return f"""## Agente: {persona['emoji']} {persona['name']}
Voce e um agente especializado com estilo {persona['style']}.
Seu foco e {persona['focus']}."""

    def _format_player_section(self, player: PlayerData) -> str:
        """Format player data section."""
        lines = [
            "## Estado do Desenvolvedor",
            f"- Level: {player.level} ({player.player_class})",
            f"- XP: {player.xp}",
        ]

        # Recent moods
        if player.recent_moods:
            latest_mood = player.recent_moods[-1]
            mood_str = latest_mood.get("mood", "unknown")
            energy = latest_mood.get("energy", "?")
            lines.append(f"- Ultimo humor: {mood_str} (energia: {energy}/5)")

        # Challenges
        if player.challenges:
            lines.append("\n### Desafios Recentes")
            for ch in player.challenges[-3:]:  # Last 3
                text = ch.get("text", "")[:200]
                ts = ch.get("timestamp", "")[:10]
                lines.append(f"- [{ts}] {text}...")

        # Wins
        if player.wins:
            lines.append("\n### Vitorias Recentes")
            for win in player.wins[-3:]:
                text = win.get("text", "")[:100]
                ts = win.get("timestamp", "")[:10]
                lines.append(f"- [{ts}] {text}")

        # Achievements
        if player.achievements:
            lines.append(f"\n### Conquistas: {', '.join(player.achievements[:5])}")

        return "\n".join(lines)

    def _format_sessions_section(self, sessions: list[SessionMatch]) -> str:
        """Format relevant sessions section."""
        lines = ["## Sessoes Relevantes do Projeto"]

        for i, session in enumerate(sessions, 1):
            score_pct = int(session.similarity_score * 100)
            ts = session.timestamp[:16] if session.timestamp else "?"
            branch = session.branch or "?"

            lines.append(f"\n### Sessao {i} (relevancia: {score_pct}%)")
            lines.append(f"- Data: {ts}")
            lines.append(f"- Branch: {branch}")

            if session.message:
                lines.append(f"- Mensagem: {session.message[:150]}")

            if session.files_changed:
                lines.append(f"- Arquivos alterados: {session.files_changed}")

            # Preview of searchable content
            if session.preview:
                preview = session.preview[:300].replace("\n", " ")
                lines.append(f"- Contexto: {preview}...")

        return "\n".join(lines)

    def _format_chats_section(self, chats: list[dict]) -> str:
        """Format recent chats section."""
        if not chats:
            return ""

        lines = ["## Conversas Anteriores"]
        for chat in chats[-5:]:
            role = chat.get("role", "?")
            content = chat.get("content", "")[:200]
            lines.append(f"- {role}: {content}...")

        return "\n".join(lines)

    def get_agent_info(self, agent_type: str) -> dict:
        """Get agent information.

        Args:
            agent_type: Type of agent

        Returns:
            Agent persona dict
        """
        return AGENT_PERSONAS.get(agent_type, AGENT_PERSONAS["mentor"])
