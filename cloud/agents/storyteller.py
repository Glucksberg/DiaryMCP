from __future__ import annotations

from datetime import datetime
from typing import Dict

from .base_agent import BaseAgent


class StorytellerAgent(BaseAgent):
    name = "storyteller"

    def process(self, context: Dict) -> Dict:
        metadata = context.get("metadata", {})
        git = context.get("git", {})
        files = context.get("files", {})
        session_time = metadata.get("timestamp")
        timestamp = self._format_timestamp(session_time)

        technical = self._technical_summary(git, files)
        personal = self._personal_summary(metadata)

        return {
            "narrative": {
                "technical": technical,
                "personal": personal,
            }
        }

    def confidence(self, analysis: Dict) -> float:
        narrative = analysis.get("narrative", {})
        if narrative.get("technical") and narrative.get("personal"):
            return 0.75
        return 0.5

    def _format_timestamp(self, value: str | None) -> str:
        if not value:
            return "uma sessão recente"
        try:
            dt = datetime.fromisoformat(value)
            return dt.strftime("%d/%m %H:%M")
        except ValueError:
            return value

    def _technical_summary(self, git: Dict, files: Dict) -> str:
        branch = git.get("branch", "unknown")
        change_count = len(git.get("current_changes", []))
        top_hotspot = files.get("hotspots", [{}])
        hotspot = top_hotspot[0].get("path") if top_hotspot else None
        parts = [f"Trabalhando no branch {branch}"]
        parts.append(f"{change_count} arquivos sofreram alterações significativas.")
        if hotspot:
            parts.append(f"O arquivo com maior churn foi {hotspot}.")
        return " ".join(parts)

    def _personal_summary(self, metadata: Dict) -> str:
        user = metadata.get("user", "dev")
        duration = metadata.get("session_duration", 0)
        note = metadata.get("note")
        summary = f"{user} registrou progresso em {round(duration/60, 1)} minutos ativos."
        if note:
            summary += f" Nota: {note}."
        return summary
