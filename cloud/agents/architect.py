from __future__ import annotations

from typing import Any, Dict, List

from .base_agent import BaseAgent


class ArchitectAgent(BaseAgent):
    name = "architect"

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        git = context.get("git", {})
        files = context.get("files", {})
        decisions = self._infer_decisions(git, files)
        tradeoffs = self._infer_tradeoffs(decisions, git)
        risks = self._infer_risks(git)
        recommendations = self._recommendations(files, risks)

        return {
            "decisions": decisions,
            "tradeoffs": tradeoffs,
            "risks": risks,
            "recommendations": recommendations,
        }

    def confidence(self, analysis: Dict[str, Any]) -> float:
        total = len(analysis.get("decisions", [])) + len(analysis.get("risks", []))
        return min(0.9, 0.4 + 0.1 * total)

    def _infer_decisions(self, git: Dict[str, Any], files: Dict[str, Any]) -> List[Dict[str, Any]]:
        decisions: List[Dict[str, Any]] = []
        changes = git.get("current_changes", [])
        hotspots = files.get("hotspots", [])
        if len(changes) > 5:
            decisions.append(
                {
                    "type": "refactor",
                    "description": "Mudança ampla indica refatoração estrutural",
                    "impacto": "Pode afetar múltiplos módulos",
                    "alternativas": ["Dividir em PRs menores", "Adicionar testes adicionais"],
                }
            )
        if hotspots:
            decisions.append(
                {
                    "type": "hotspot",
                    "description": f"Área crítica: {hotspots[0]['path']}",
                    "impacto": "Alta taxa de churn sugere debt",
                    "alternativas": ["Extrair módulo", "Adicionar cobertura de testes"],
                }
            )
        return decisions

    def _infer_tradeoffs(self, decisions: List[Dict[str, Any]], git: Dict[str, Any]) -> List[Dict[str, Any]]:
        tradeoffs: List[Dict[str, Any]] = []
        if decisions and git.get("untracked_files"):
            tradeoffs.append(
                {
                    "escolhido": "Velocidade",
                    "sacrificado": "Organização do workspace",
                    "justificativa": "Existem arquivos não versionados durante mudança estrutural.",
                }
            )
        return tradeoffs

    def _infer_risks(self, git: Dict[str, Any]) -> List[Dict[str, Any]]:
        risks: List[Dict[str, Any]] = []
        if git.get("merge_conflicts"):
            risks.append(
                {
                    "type": "merge_conflict",
                    "severity": "high",
                    "description": "Conflitos de merge pendentes",
                    "mitigacao": "Resolver conflitos antes de prosseguir",
                }
            )
        if git.get("stashes", 0) > 3:
            risks.append(
                {
                    "type": "stash_overload",
                    "severity": "medium",
                    "description": "Muitos stashes podem indicar fluxo confuso",
                    "mitigacao": "Revisar e aplicar stashes antigos",
                }
            )
        return risks

    def _recommendations(self, files: Dict[str, Any], risks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        recs: List[Dict[str, Any]] = []
        hotspots = files.get("hotspots", [])
        if hotspots:
            recs.append(
                {
                    "prioridade": "high",
                    "acao": f"Isolar responsabilidade de {hotspots[0]['path']}",
                    "beneficio": "Reduz churn e facilita testes",
                }
            )
        if not risks:
            recs.append(
                {
                    "prioridade": "medium",
                    "acao": "Documentar decisões tomadas",
                    "beneficio": "Melhora o alinhamento do time",
                }
            )
        return recs
