"""
===========================================================================
  ____  _                  __  __  ____ ____    ____  ____   ____
 |  _ \(_) __ _ _ __ _   _|  \/  |/ ___|  _ \  |  _ \|  _ \ / ___|
 | | | | |/ _` | '__| | | | |\/| | |   | |_) | | |_) | |_) | |  _
 | |_| | | (_| | |  | |_| | |  | | |___|  __/  |  _ <|  __/| |_| |
 |____/|_|\__,_|_|   \__, |_|  |_|\____|_|     |_| \_\_|    \____|
                     |___/

  A JORNADA DO DESENVOLVEDOR CONSCIENTE

  Bot Telegram RPG - Entry Point
===========================================================================
"""

from __future__ import annotations

import os
import sys
import logging
from pathlib import Path
from typing import Optional

import yaml

try:
    from telegram.ext import Application, CommandHandler, CallbackQueryHandler
except ImportError:
    print("ERRO: python-telegram-bot nao instalado!")
    print("Execute: pip install 'python-telegram-bot>=20'")
    sys.exit(1)

# Import relativo ou absoluto dependendo de como o script é executado
try:
    from rpg_handlers import RPGHandlers, RPGOrchestratorClient
except ImportError:
    from cloud.telegram.rpg_handlers import RPGHandlers, RPGOrchestratorClient

# Configurar logging epico
logging.basicConfig(
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def load_config() -> dict:
    """Carregar configuracao do credentials.yaml."""
    # Detectar diretorio do DiaryMCP
    script_dir = Path(__file__).parent.resolve()
    diarymcp_root = script_dir.parent.parent  # cloud/telegram -> cloud -> DiaryMCP

    # Tentar varios caminhos
    possible_paths = [
        diarymcp_root / ".diary/config/credentials.yaml",  # Caminho absoluto a partir do script
        Path(".diary/config/credentials.yaml"),  # Relativo ao CWD
        Path("~/.diary/config/credentials.yaml").expanduser(),
        Path("/root/DiaryMCP/.diary/config/credentials.yaml"),  # Hardcoded fallback
        Path(os.environ.get("DIARY_CONFIG", "")).parent / "credentials.yaml",
    ]

    for config_path in possible_paths:
        if config_path.exists():
            logger.info(f"Carregando config de: {config_path}")
            with open(config_path) as f:
                return yaml.safe_load(f)

    # Tentar variaveis de ambiente
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if token:
        return {
            "telegram": {"bot_token": token},
            "cloud": {"api_url": os.environ.get("DIARY_API_URL", "http://localhost:8000")}
        }

    raise FileNotFoundError(
        "Arquivo de credenciais nao encontrado!\n"
        "Crie .diary/config/credentials.yaml com:\n"
        "  telegram:\n"
        "    bot_token: 'SEU_TOKEN_AQUI'"
    )


def create_bot(config: dict) -> Application:
    """Criar instancia do bot RPG."""
    # Extrair configuracoes
    telegram_config = config.get("telegram", {})
    cloud_config = config.get("cloud", {})

    token = telegram_config.get("bot_token")
    if not token:
        raise ValueError("bot_token nao configurado em credentials.yaml")

    orchestrator_url = cloud_config.get("api_url") or "http://localhost:8000"
    api_key = cloud_config.get("api_key")

    # Encontrar diretorio .diary
    diary_path = Path(".diary")
    if not diary_path.exists():
        diary_path = Path.home() / ".diary"

    logger.info(f"Usando diary_path: {diary_path}")
    logger.info(f"Conectando ao orquestrador: {orchestrator_url}")

    # Criar cliente e handlers
    client = RPGOrchestratorClient(
        base_url=orchestrator_url,
        api_key=api_key,
        diary_path=str(diary_path)
    )
    handlers = RPGHandlers(client)

    # Criar aplicacao
    app = Application.builder().token(token).build()

    # Registrar comandos
    commands = [
        # Menu principal
        ("start", handlers.start),
        ("help", handlers.start),

        # Captura e analise
        ("capture", handlers.capture),
        ("agents", handlers.agents),
        ("last", handlers.last),
        ("status", handlers.status),

        # Busca e conversa com agentes
        ("search", handlers.search),
        ("ask", handlers.ask),

        # Diario pessoal
        ("journal", handlers.journal),
        ("mood", handlers.mood),
        ("energy", handlers.energy),
        ("challenge", handlers.challenge),
        ("win", handlers.win),

        # Gamificacao
        ("quest", handlers.quest),
        ("stats", handlers.stats),
        ("achievements", handlers.achievements),
        ("timeline", handlers.timeline),
        ("oracle", handlers.oracle),
    ]

    for command, handler in commands:
        app.add_handler(CommandHandler(command, handler))
        logger.info(f"Comando registrado: /{command}")

    # CallbackQueryHandler para botoes inline
    app.add_handler(CallbackQueryHandler(
        handlers.download_agents_callback,
        pattern="^download_agents:"
    ))
    logger.info("Callback registrado: download_agents")

    app.add_handler(CallbackQueryHandler(
        handlers.download_search_callback,
        pattern="^download_search:"
    ))
    logger.info("Callback registrado: download_search")

    app.add_handler(CallbackQueryHandler(
        handlers.badge_callback,
        pattern="^badge_"
    ))
    logger.info("Callback registrado: badge")

    return app


def print_banner():
    """Imprimir banner epico."""
    banner = """
===========================================================================

    ____  _                  __  __  ____ ____    ____  ____   ____
   |  _ \\(_) __ _ _ __ _   _|  \\/  |/ ___|  _ \\  |  _ \\|  _ \\ / ___|
   | | | | |/ _` | '__| | | | |\\/| | |   | |_) | | |_) | |_) | |  _
   | |_| | | (_| | |  | |_| | |  | | |___|  __/  |  _ <|  __/| |_| |
   |____/|_|\\__,_|_|   \\__, |_|  |_|\\____|_|     |_| \\_\\_|    \\____|
                       |___/

                  A JORNADA DO DESENVOLVEDOR CONSCIENTE

===========================================================================

    COMANDOS DISPONIVEIS:

    /start        - Menu principal
    /capture      - Capturar sessao
    /agents       - Consultar os 4 Agentes
    /search       - Busca semantica
    /ask          - Perguntar aos agentes (RAG)
    /journal      - Diario pessoal
    /mood         - Registrar humor
    /energy       - Registrar energia
    /challenge    - Registrar desafio
    /win          - Registrar vitoria
    /quest        - Ver missoes
    /stats        - Estatisticas
    /achievements - Conquistas
    /timeline     - Timeline do dia
    /oracle       - Pedir insight
    /status       - Status do sistema

===========================================================================
"""
    print(banner)


def main():
    """Entry point principal."""
    print_banner()

    logger.info("Carregando configuracao...")

    try:
        config = load_config()
    except FileNotFoundError as e:
        logger.error(str(e))
        sys.exit(1)

    logger.info("Criando bot...")

    try:
        app = create_bot(config)
    except ValueError as e:
        logger.error(f"Erro de configuracao: {e}")
        sys.exit(1)

    logger.info("="*50)
    logger.info("  BOT INICIADO! A JORNADA COMECA...")
    logger.info("="*50)
    logger.info("")
    logger.info("Pressione Ctrl+C para parar")
    logger.info("")

    # Iniciar polling
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
