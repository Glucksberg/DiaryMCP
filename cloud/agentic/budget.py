"""
Controle de recursos (budget) para o agente.

Previne loops infinitos, controla custos e garante timeouts.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from shared.utils.logging import get_logger

logger = get_logger(__name__)


class BudgetExhausted(Exception):
    """Exceção quando o budget é esgotado."""
    pass


class CircuitState(Enum):
    """Estados do circuit breaker."""
    CLOSED = "closed"      # Funcionando normalmente
    OPEN = "open"          # Bloqueado por falhas
    HALF_OPEN = "half_open"  # Testando se pode reabrir


@dataclass
class AgentBudget:
    """
    Controle de recursos para uma execução do agente.

    Limita:
    - Número máximo de iterações (steps)
    - Número máximo de chamadas de tools
    - Tempo total de execução
    - Tokens totais no contexto
    """

    # Limites configuráveis
    max_steps: int = 5
    max_tool_calls: int = 8
    max_time_seconds: float = 30.0
    max_context_tokens: int = 6000

    # Estado atual (gerenciado internamente)
    current_step: int = field(default=0, init=False)
    current_tool_calls: int = field(default=0, init=False)
    current_tokens: int = field(default=0, init=False)
    start_time: float = field(default=0.0, init=False)

    # Histórico para debug
    tool_history: list = field(default_factory=list, init=False)

    def start(self):
        """Inicia a contagem do budget."""
        self.start_time = time.time()
        self.current_step = 0
        self.current_tool_calls = 0
        self.current_tokens = 0
        self.tool_history = []
        logger.debug("Budget iniciado: max_steps=%d, timeout=%ds",
                    self.max_steps, self.max_time_seconds)

    def can_continue(self) -> bool:
        """Verifica se o agente pode continuar o loop."""
        # Check steps
        if self.current_step >= self.max_steps:
            logger.warning("Budget esgotado: max_steps atingido (%d)", self.max_steps)
            return False

        # Check timeout
        elapsed = time.time() - self.start_time
        if elapsed > self.max_time_seconds:
            logger.warning("Budget esgotado: timeout (%0.1fs)", elapsed)
            return False

        # Check tool calls
        if self.current_tool_calls >= self.max_tool_calls:
            logger.warning("Budget esgotado: max_tool_calls atingido (%d)",
                          self.max_tool_calls)
            return False

        # Check tokens
        if self.current_tokens >= self.max_context_tokens:
            logger.warning("Budget esgotado: max_tokens atingido (%d)",
                          self.current_tokens)
            return False

        return True

    def increment_step(self):
        """Incrementa o contador de steps."""
        self.current_step += 1
        logger.debug("Step %d/%d", self.current_step, self.max_steps)

    def record_tool_call(self, tool_name: str, tokens_used: int = 0):
        """Registra uma chamada de tool."""
        self.current_tool_calls += 1
        self.current_tokens += tokens_used
        self.tool_history.append({
            "tool": tool_name,
            "step": self.current_step,
            "tokens": tokens_used,
            "timestamp": time.time() - self.start_time
        })
        logger.debug("Tool call: %s (total: %d/%d, tokens: %d)",
                    tool_name, self.current_tool_calls, self.max_tool_calls,
                    self.current_tokens)

    def get_remaining(self) -> dict:
        """Retorna recursos restantes."""
        elapsed = time.time() - self.start_time
        return {
            "steps_remaining": self.max_steps - self.current_step,
            "tool_calls_remaining": self.max_tool_calls - self.current_tool_calls,
            "time_remaining": max(0, self.max_time_seconds - elapsed),
            "tokens_remaining": self.max_context_tokens - self.current_tokens
        }

    def get_summary(self) -> dict:
        """Retorna resumo do uso do budget."""
        elapsed = time.time() - self.start_time if self.start_time else 0
        return {
            "steps_used": self.current_step,
            "tool_calls": self.current_tool_calls,
            "tokens_used": self.current_tokens,
            "time_elapsed": round(elapsed, 2),
            "tool_history": self.tool_history
        }


@dataclass
class CircuitBreaker:
    """
    Circuit breaker para prevenir falhas em cascata.

    Se o agente falhar N vezes seguidas, bloqueia novas chamadas
    por um período para evitar sobrecarga.
    """

    failure_threshold: int = 3
    reset_timeout_seconds: float = 60.0

    # Estado interno
    failure_count: int = field(default=0, init=False)
    last_failure_time: float = field(default=0.0, init=False)
    state: CircuitState = field(default=CircuitState.CLOSED, init=False)

    def can_execute(self) -> bool:
        """Verifica se pode executar."""
        if self.state == CircuitState.CLOSED:
            return True

        if self.state == CircuitState.OPEN:
            # Verificar se passou o timeout para tentar reabrir
            elapsed = time.time() - self.last_failure_time
            if elapsed >= self.reset_timeout_seconds:
                logger.info("Circuit breaker: HALF_OPEN (testando)")
                self.state = CircuitState.HALF_OPEN
                return True
            return False

        # HALF_OPEN: permite uma tentativa
        return True

    def record_success(self):
        """Registra sucesso."""
        if self.state == CircuitState.HALF_OPEN:
            logger.info("Circuit breaker: CLOSED (recuperado)")
            self.state = CircuitState.CLOSED
        self.failure_count = 0

    def record_failure(self):
        """Registra falha."""
        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.failure_count >= self.failure_threshold:
            logger.warning("Circuit breaker: OPEN (falhas: %d)", self.failure_count)
            self.state = CircuitState.OPEN
        elif self.state == CircuitState.HALF_OPEN:
            logger.warning("Circuit breaker: OPEN (falhou no teste)")
            self.state = CircuitState.OPEN

    def get_state(self) -> dict:
        """Retorna estado atual."""
        return {
            "state": self.state.value,
            "failure_count": self.failure_count,
            "can_execute": self.can_execute()
        }

    def get_fallback_message(self) -> str:
        """Mensagem de fallback quando o circuit está aberto."""
        return (
            "Desculpe, estou com dificuldades técnicas no momento. "
            "Por favor, tente novamente em alguns segundos ou use /search "
            "para uma busca mais simples."
        )
