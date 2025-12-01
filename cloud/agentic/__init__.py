"""
Agentic RAG - Sistema de agente inteligente com navegação iterativa.

Este módulo implementa um agente que:
1. Recebe contexto inicial (como RAG tradicional)
2. Pode decidir buscar mais informações (tool calling)
3. Mantém memória de sessão (conversação contínua)
4. Usa loop ReAct: Thought -> Action -> Observation -> Repeat
"""

from cloud.agentic.controller import AgenticController
from cloud.agentic.budget import AgentBudget
from cloud.agentic.tools import ToolRegistry
from cloud.agentic.session import SessionManager

__all__ = [
    "AgenticController",
    "AgentBudget",
    "ToolRegistry",
    "SessionManager",
]
