from __future__ import annotations

import json
import math
import statistics
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List

from shared.utils.logging import get_logger

logger = get_logger(__name__)


def _score_severity(severity: str) -> int:
    mapping = {"low": 1, "medium": 2, "high": 3, "critical": 4}
    return mapping.get(severity.lower(), 2)


def _severity_from_score(score: float) -> str:
    if score < 1.5:
        return "low"
    if score < 2.5:
        return "medium"
    if score < 3.5:
        return "high"
    return "critical"


@dataclass
class ConsensusMetadata:
    total_agents: int
    average_confidence: float
    timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_agents": self.total_agents,
            "average_confidence": self.average_confidence,
            "timestamp": self.timestamp,
        }


class ByzantineConsensus:
    def __init__(self, min_agreement: float = 0.66) -> None:
        self.min_agreement = min_agreement

    def achieve_consensus(self, agent_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        logger.info("Achieving consensus from %d agent results", len(agent_results))

        if not agent_results:
            logger.warning("No agent results provided for consensus")
            return {
                "facts": [],
                "insights": [],
                "risks": [],
                "recommendations": [],
                "narrative": {},
                "metadata": ConsensusMetadata(0, 0.0, self._now()).to_dict(),
            }

        facts = self._aggregate_lists(agent_results, "facts")
        logger.debug("Aggregated %d facts", len(facts))

        insights = self._aggregate_lists(agent_results, "insights")
        logger.debug("Aggregated %d insights", len(insights))

        risks = self._aggregate_risks(agent_results)
        logger.debug("Aggregated %d risks", len(risks))

        recommendations = self._aggregate_lists(agent_results, "recommendations")
        logger.debug("Aggregated %d recommendations", len(recommendations))

        narrative = self._merge_narratives(agent_results)

        metadata = ConsensusMetadata(
            total_agents=len(agent_results),
            average_confidence=self._average_confidence(agent_results.values()),
            timestamp=self._now(),
        ).to_dict()

        logger.info(
            "Consensus achieved: facts=%d, insights=%d, risks=%d, recommendations=%d, avg_confidence=%.2f",
            len(facts),
            len(insights),
            len(risks),
            len(recommendations),
            metadata["average_confidence"],
        )

        return {
            "facts": facts,
            "insights": insights,
            "risks": risks,
            "recommendations": recommendations,
            "narrative": narrative,
            "metadata": metadata,
        }

    def _aggregate_lists(self, agent_results: Dict[str, Dict[str, Any]], key: str) -> List[Any]:
        counts: Dict[str, int] = defaultdict(int)
        items: Dict[str, Any] = {}

        for result in agent_results.values():
            analysis = result.get("analysis", {}) if isinstance(result, dict) else {}
            values = analysis.get(key, []) if isinstance(analysis, dict) else []
            if not isinstance(values, Iterable):
                continue
            for value in values:
                encoded = json.dumps(value, sort_keys=True)
                counts[encoded] += 1
                items[encoded] = value

        threshold = max(1, math.ceil(len(agent_results) * self.min_agreement))
        return [items[key] for key, count in counts.items() if count >= threshold]

    def _aggregate_risks(self, agent_results: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        aggregates: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"votes": 0, "severity": []})

        for result in agent_results.values():
            risks = result.get("analysis", {}).get("risks", [])
            if not isinstance(risks, Iterable):
                continue
            for risk in risks:
                description = risk.get("description") or risk.get("descrição") or json.dumps(risk)
                key = description.lower()
                aggregates[key]["votes"] += 1
                severity = risk.get("severity") or risk.get("severidade")
                if severity:
                    aggregates[key]["severity"].append(_score_severity(severity))
                aggregates[key]["risk"] = risk

        threshold = max(1, math.ceil(len(agent_results) * self.min_agreement))
        output = []
        for data in aggregates.values():
            if data["votes"] >= threshold:
                severity_scores = data["severity"] or [2]
                consensus_severity = _severity_from_score(statistics.mean(severity_scores))
                output.append(
                    {
                        "risk": data["risk"],
                        "consensus_severity": consensus_severity,
                        "votes": data["votes"],
                    }
                )
        return output

    def _merge_narratives(self, agent_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        technical: List[str] = []
        personal: List[str] = []
        for result in agent_results.values():
            narrative = result.get("analysis", {}).get("narrative")
            if isinstance(narrative, dict):
                tech = narrative.get("technical")
                if tech:
                    technical.append(tech)
                pers = narrative.get("personal")
                if pers:
                    personal.append(pers)
        return {
            "technical": technical[0] if technical else None,
            "personal": personal[0] if personal else None,
        }

    def _average_confidence(self, results: Iterable[Dict[str, Any]]) -> float:
        scores = [result.get("confidence", 0.0) for result in results]
        if not scores:
            return 0.0
        return round(sum(scores) / len(scores), 3)

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()
