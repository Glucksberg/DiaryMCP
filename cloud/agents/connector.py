from __future__ import annotations

from collections import Counter
from typing import Dict, List

from .base_agent import BaseAgent


class ConnectorAgent(BaseAgent):
    name = "connector"

    def process(self, context: Dict) -> Dict:
        files = context.get("files", {})
        todos = context.get("todos", [])
        connections = self._find_connections(files)
        patterns = self._detect_patterns(todos)
        suggestions = self._suggest_next_steps(connections, patterns)
        return {
            "connections": connections,
            "patterns": patterns,
            "suggestions": suggestions,
        }

    def confidence(self, analysis: Dict) -> float:
        return 0.65 if analysis.get("connections") else 0.45

    def _find_connections(self, files: Dict) -> List[Dict]:
        hotspots = files.get("hotspots", [])
        return [
            {
                "type": "hotspot",
                "path": hotspot.get("path"),
                "reason": "Arquivo frequentemente modificado",
            }
            for hotspot in hotspots[:5]
        ]

    def _detect_patterns(self, todos: List[Dict]) -> List[Dict]:
        counter = Counter(todo.get("type") for todo in todos)
        return [
            {"pattern": todo_type, "count": count}
            for todo_type, count in counter.items()
        ]

    def _suggest_next_steps(self, connections: List[Dict], patterns: List[Dict]) -> List[str]:
        suggestions = []
        if connections:
            suggestions.append("Priorizar revisão dos hotspots destacados.")
        if any(p.get("pattern") == "TODO" for p in patterns):
            suggestions.append("Converter TODOs críticos em tarefas no backlog.")
        return suggestions
