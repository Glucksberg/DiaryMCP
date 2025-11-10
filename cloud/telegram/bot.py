from __future__ import annotations

from typing import Optional

try:  # pragma: no cover - optional dependency
    from telegram.ext import Application, CommandHandler
except ImportError:  # pragma: no cover - optional dependency
    Application = None

from .handlers import DiaryHandlers, OrchestratorClient


class DiaryMCPBot:
    """Telegram bot that surfaces orchestrator insights."""

    def __init__(self, token: str, orchestrator_api: str, *, orchestrator_api_key: Optional[str] = None) -> None:
        if Application is None:
            raise ImportError("python-telegram-bot não está instalado. Adicione 'python-telegram-bot>=20' às dependências.")

        self.client = OrchestratorClient(orchestrator_api, api_key=orchestrator_api_key)
        self.handlers = DiaryHandlers(self.client)
        self.app = Application.builder().token(token).build()
        self._register()

    def _register(self) -> None:
        self.app.add_handler(CommandHandler("start", self.handlers.start))
        self.app.add_handler(CommandHandler("status", self.handlers.status))
        self.app.add_handler(CommandHandler("last", self.handlers.last_session))

    def run_polling(self) -> None:
        self.app.run_polling()
