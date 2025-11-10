"""Agent registrations."""

from typing import Dict

from .architect import ArchitectAgent
from .base_agent import BaseAgent
from .code_reviewer import CodeReviewerAgent
from .connector import ConnectorAgent
from .storyteller import StorytellerAgent

AgentRegistry = Dict[str, BaseAgent]


def build_default_agent_registry() -> AgentRegistry:
    return {
        agent.name: agent
        for agent in (
            ArchitectAgent(),
            CodeReviewerAgent(),
            StorytellerAgent(),
            ConnectorAgent(),
        )
    }


__all__ = [
    "BaseAgent",
    "ArchitectAgent",
    "CodeReviewerAgent",
    "StorytellerAgent",
    "ConnectorAgent",
    "AgentRegistry",
    "build_default_agent_registry",
]
