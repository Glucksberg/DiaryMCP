"""Tests for cloud.orchestrator.consensus."""

import pytest

from cloud.orchestrator.consensus import ByzantineConsensus, ConsensusMetadata


class TestByzantineConsensus:
    """Tests for ByzantineConsensus."""

    @pytest.fixture
    def consensus(self):
        """Create consensus instance."""
        return ByzantineConsensus(min_agreement=0.66)

    def test_empty_agent_results(self, consensus):
        """Test consensus with no agent results."""
        result = consensus.achieve_consensus({})

        assert result["facts"] == []
        assert result["insights"] == []
        assert result["risks"] == []
        assert result["recommendations"] == []
        assert result["narrative"] == {}
        assert result["metadata"]["total_agents"] == 0

    def test_single_agent_below_threshold(self, consensus):
        """Test that single agent (< 66%) doesn't create consensus."""
        agent_results = {
            "architect": {
                "analysis": {
                    "facts": ["Fact 1"],
                    "insights": ["Insight 1"],
                    "risks": [],
                    "recommendations": [],
                },
                "confidence": 0.8,
            }
        }

        # With min_agreement=0.66 and 1 agent, nothing meets threshold
        result = consensus.achieve_consensus(agent_results)

        # Single agent doesn't meet 66% threshold (need at least 2 for consensus)
        assert len(result["facts"]) == 0
        assert result["metadata"]["total_agents"] == 1

    def test_multiple_agents_with_agreement(self, consensus):
        """Test consensus with multiple agents agreeing."""
        agent_results = {
            "agent1": {
                "analysis": {
                    "facts": ["Common fact"],
                    "insights": ["Common insight"],
                },
                "confidence": 0.7,
            },
            "agent2": {
                "analysis": {
                    "facts": ["Common fact"],  # Same fact
                    "insights": ["Different insight"],
                },
                "confidence": 0.8,
            },
            "agent3": {
                "analysis": {
                    "facts": ["Common fact"],  # Same fact again
                    "insights": ["Common insight"],  # Same as agent1
                },
                "confidence": 0.6,
            },
        }

        result = consensus.achieve_consensus(agent_results)

        # "Common fact" appears in all 3, meets threshold
        assert len(result["facts"]) >= 1
        # "Common insight" appears in 2/3, meets threshold
        assert len(result["insights"]) >= 1
        assert result["metadata"]["total_agents"] == 3
        assert result["metadata"]["average_confidence"] == 0.7

    def test_risk_aggregation(self, consensus):
        """Test that risks are aggregated with severity consensus."""
        agent_results = {
            "agent1": {
                "analysis": {
                    "risks": [{"description": "High complexity", "severity": "high"}]
                },
                "confidence": 0.8,
            },
            "agent2": {
                "analysis": {
                    "risks": [{"description": "High complexity", "severity": "medium"}]  # Same risk, different severity
                },
                "confidence": 0.7,
            },
            "agent3": {
                "analysis": {
                    "risks": [{"description": "High complexity", "severity": "high"}]
                },
                "confidence": 0.9,
            },
        }

        result = consensus.achieve_consensus(agent_results)

        # Risk should appear with consensus severity
        assert len(result["risks"]) >= 1
        risk = result["risks"][0]
        assert "consensus_severity" in risk
        assert risk["consensus_severity"] in ["low", "medium", "high", "critical"]

    def test_narrative_merging(self, consensus):
        """Test narrative merging (takes first non-empty)."""
        agent_results = {
            "storyteller": {
                "analysis": {
                    "narrative": {
                        "technical": "Technical narrative",
                        "personal": "Personal narrative",
                    }
                },
                "confidence": 0.8,
            },
            "other_agent": {
                "analysis": {},
                "confidence": 0.6,
            },
        }

        result = consensus.achieve_consensus(agent_results)

        assert result["narrative"]["technical"] == "Technical narrative"
        assert result["narrative"]["personal"] == "Personal narrative"

    def test_average_confidence_calculation(self, consensus):
        """Test that average confidence is calculated correctly."""
        agent_results = {
            "agent1": {"analysis": {}, "confidence": 0.5},
            "agent2": {"analysis": {}, "confidence": 0.7},
            "agent3": {"analysis": {}, "confidence": 0.9},
        }

        result = consensus.achieve_consensus(agent_results)

        # Average of 0.5, 0.7, 0.9 = 0.7
        assert result["metadata"]["average_confidence"] == 0.7

    def test_metadata_structure(self, consensus, sample_agent_results):
        """Test that metadata has correct structure."""
        result = consensus.achieve_consensus(sample_agent_results)

        metadata = result["metadata"]
        assert "total_agents" in metadata
        assert "average_confidence" in metadata
        assert "timestamp" in metadata
        assert metadata["total_agents"] == len(sample_agent_results)
        assert 0 <= metadata["average_confidence"] <= 1


class TestConsensusMetadata:
    """Tests for ConsensusMetadata dataclass."""

    def test_to_dict(self):
        """Test that to_dict converts correctly."""
        metadata = ConsensusMetadata(
            total_agents=3,
            average_confidence=0.75,
            timestamp="2025-11-28T10:00:00Z",
        )

        result = metadata.to_dict()

        assert result == {
            "total_agents": 3,
            "average_confidence": 0.75,
            "timestamp": "2025-11-28T10:00:00Z",
        }
