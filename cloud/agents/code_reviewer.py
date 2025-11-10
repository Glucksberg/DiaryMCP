from __future__ import annotations

from typing import Dict, List

from .base_agent import BaseAgent


class CodeReviewerAgent(BaseAgent):
    name = "code_reviewer"

    def process(self, context: Dict) -> Dict:
        git = context.get("git", {})
        todos = context.get("todos", [])
        findings = self._build_findings(git, todos)
        facts = self._extract_facts(git)
        insights = self._insights(findings, todos)
        recommendations = [
            {
                "action": f["summary"],
                "priority": f["severity"],
                "benefit": "Melhora qualidade do código",
            }
            for f in findings[:3]
        ]

        return {
            "facts": facts,
            "insights": insights,
            "findings": findings,
            "recommendations": recommendations,
        }

    def confidence(self, analysis: Dict) -> float:
        findings = analysis.get("findings", [])
        return 0.7 if findings else 0.5

    def _build_findings(self, git: Dict, todos: List[Dict]) -> List[Dict]:
        findings: List[Dict] = []
        for change in git.get("current_changes", []):
            if change.get("lines_added", 0) > 200:
                findings.append(
                    {
                        "severity": "high",
                        "summary": f"Arquivo {change['file']} recebeu muitas linhas. Divida em partes menores.",
                        "file": change["file"],
                    }
                )
            if change.get("type") == "D":
                findings.append(
                    {
                        "severity": "medium",
                        "summary": f"Arquivo {change['file']} removido. Confirme se testes cobrem o cenário.",
                        "file": change["file"],
                    }
                )

        if todos:
            findings.append(
                {
                    "severity": "medium",
                    "summary": "Há TODOs/ FIXMEs presentes. Considere resolvê-los antes do merge.",
                    "file": todos[0]["file"],
                }
            )

        return findings

    def _extract_facts(self, git: Dict) -> List[str]:
        branch = git.get("branch", "unknown")
        change_count = len(git.get("current_changes", []))
        return [f"Branch {branch}", f"{change_count} arquivos com alterações"]

    def _insights(self, findings: List[Dict], todos: List[Dict]) -> List[str]:
        insights: List[str] = []
        if any(f["severity"] == "high" for f in findings):
            insights.append("Existe risco alto devido a alterações extensas.")
        if todos:
            insights.append("TODOs indicam débito técnico imediato.")
        return insights
