from __future__ import annotations

from typing import Optional

import requests

try:  # pragma: no cover - optional dependency
    from telegram import Update
    from telegram.ext import ContextTypes
except ImportError:  # pragma: no cover - optional dependency
    Update = None
    ContextTypes = None

from .notifications import format_session_summary


class OrchestratorClient:
    def __init__(self, base_url: str, api_key: Optional[str] = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def health(self) -> dict:
        response = requests.get(f"{self.base_url}/health", headers=self._headers(), timeout=5)
        response.raise_for_status()
        return response.json()

    def latest_session(self) -> Optional[dict]:
        response = requests.get(
            f"{self.base_url}/sessions",
            headers=self._headers(),
            params={"limit": 1},
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()
        items = data.get("items", [])
        return items[0] if items else None


class DiaryHandlers:
    def __init__(self, client: OrchestratorClient):
        self.client = client

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "DiaryMCP conectado! Use /status para ver a saúde do orquestrador ou /last para a última sessão."
        )

    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            health = self.client.health()
            message = (
                f"✅ Orquestrador ativo\n"
                f"Serviço: {health.get('service')}\n"
                f"Versão: {health.get('version')}"
            )
        except requests.RequestException as exc:
            message = f"❌ Não foi possível checar status: {exc}"
        await update.message.reply_text(message)

    async def last_session(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            session = self.client.latest_session()
        except requests.RequestException as exc:
            await update.message.reply_text(f"❌ Erro consultando orquestrador: {exc}")
            return

        if not session:
            await update.message.reply_text("Nenhuma sessão encontrada ainda.")
            return

        summary = format_session_summary(session)
        await update.message.reply_text(summary, disable_web_page_preview=True)
