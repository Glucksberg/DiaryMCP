"""
===========================================================================
  ____  _                  __  __  ____ ____    ____  ____   ____
 |  _ \(_) __ _ _ __ _   _|  \/  |/ ___|  _ \  |  _ \|  _ \ / ___|
 | | | | |/ _` | '__| | | | |\/| | |   | |_) | | |_) | |_) | |  _
 | |_| | | (_| | |  | |_| | |  | | |___|  __/  |  _ <|  __/| |_| |
 |____/|_|\__,_|_|   \__, |_|  |_|\____|_|     |_| \_\_|    \____|
                     |___/

  A JORNADA DO DESENVOLVEDOR CONSCIENTE
===========================================================================
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum

import requests

try:
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import ContextTypes
except ImportError:
    Update = None
    ContextTypes = None


# ===========================================================================
# SISTEMA DE CLASSES DO DESENVOLVEDOR
# ===========================================================================

class DevClass(Enum):
    """Classes baseadas no estilo de código do desenvolvedor."""

    NOVATO = ("Novato", "Iniciando a jornada", "")
    ARQUITETO = ("Arquiteto", "Mestre das estruturas", "")
    CODE_KNIGHT = ("Code Knight", "Cavaleiro dos bug fixes", "")
    TEST_WIZARD = ("Test Wizard", "Mago dos testes", "")
    REFACTOR_MONK = ("Refactor Monk", "Monge da limpeza", "")
    DOC_BARD = ("Doc Bard", "Bardo das documentacoes", "")
    FEATURE_RANGER = ("Feature Ranger", "Patrulheiro de features", "")
    FULL_STACK_PALADIN = ("Full Stack Paladin", "Paladino completo", "")


# ===========================================================================
# CONQUISTAS
# ===========================================================================

ACHIEVEMENTS = {
    "first_blood": {
        "name": "First Blood",
        "emoji": "",
        "desc": "Primeiro commit capturado",
        "xp": 50
    },
    "serial_committer": {
        "name": "Serial Committer",
        "emoji": "",
        "desc": "10 commits em um dia",
        "xp": 100
    },
    "bug_slayer": {
        "name": "Bug Slayer",
        "emoji": "",
        "desc": "5 commits de fix seguidos",
        "xp": 150
    },
    "night_owl": {
        "name": "Night Owl",
        "emoji": "",
        "desc": "Commit apos meia-noite",
        "xp": 75
    },
    "early_bird": {
        "name": "Early Bird",
        "emoji": "",
        "desc": "Commit antes das 7am",
        "xp": 75
    },
    "test_champion": {
        "name": "Test Champion",
        "emoji": "",
        "desc": "100% de testes passando",
        "xp": 200
    },
    "doc_hero": {
        "name": "Documentation Hero",
        "emoji": "",
        "desc": "Commit com docs detalhadas",
        "xp": 100
    },
    "refactor_master": {
        "name": "Refactor Master",
        "emoji": "",
        "desc": "Refactor sem quebrar testes",
        "xp": 250
    },
    "streak_warrior": {
        "name": "Streak Warrior",
        "emoji": "",
        "desc": "7 dias consecutivos de commits",
        "xp": 300
    },
    "mood_tracker": {
        "name": "Mood Tracker",
        "emoji": "",
        "desc": "Registrou humor por 7 dias",
        "xp": 150
    },
    "self_aware": {
        "name": "Self Aware",
        "emoji": "",
        "desc": "Correlacionou mood com produtividade",
        "xp": 200
    },
    "consensus_reached": {
        "name": "Consensus Reached",
        "emoji": "",
        "desc": "Todos os 4 agentes concordaram",
        "xp": 100
    },
    "legendary_commit": {
        "name": "Legendary Commit",
        "emoji": "",
        "desc": "Score 9.5+ dos agentes",
        "xp": 500
    }
}


# ===========================================================================
# MENSAGENS EPICAS
# ===========================================================================

WELCOME_MESSAGES = [
    "Bem-vindo de volta, {name}! Os ventos do codigo sussurram seu nome...",
    "O oraculo digital detectou sua presenca, {name}!",
    "As linhas de codigo se alinham em sua honra, {name}!",
    "{name}! O compilador sorri com sua chegada!",
]

CAPTURE_MESSAGES = [
    " Captura realizada! Os agentes estao analisando suas acoes...",
    " Sessao registrada nos pergaminhos digitais!",
    " O oraculo absorveu sua essencia de codigo!",
    " Seus feitos foram gravados nas pedras da historia!",
]

MOOD_RESPONSES = {
    "happy": " A felicidade aumenta sua forca de codigo em +20%!",
    "focused": " Modo hiperfoco ativado! Criticos de bugs aumentados!",
    "tired": " Descanse, guerreiro. Ate os mais fortes precisam recuperar MP.",
    "anxious": " Respire fundo. A ansiedade e um debuff temporario.",
    "excited": " Energia explosiva detectada! Bonus de velocidade ativo!",
    "stressed": " Stress detectado. Considere uma pocao de cafe.",
    "neutral": " Equilibrio zen. Estabilidade e uma virtude.",
}


# ===========================================================================
# CLIENTE DO ORQUESTRADOR (EXPANDIDO)
# ===========================================================================

class RPGOrchestratorClient:
    """Cliente expandido com funcionalidades RPG."""

    def __init__(self, base_url: str, api_key: Optional[str] = None, diary_path: str = ".diary"):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.diary_path = Path(diary_path)

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def health(self) -> dict:
        """Verificar saude do orquestrador."""
        response = requests.get(f"{self.base_url}/health", headers=self._headers(), timeout=5)
        response.raise_for_status()
        return response.json()

    def get_session(self, session_hash: str) -> Optional[dict]:
        """Buscar sessao especifica."""
        response = requests.get(
            f"{self.base_url}/sessions/{session_hash}",
            headers=self._headers(),
            timeout=10
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()

    def latest_session(self) -> Optional[dict]:
        """Buscar ultima sessao."""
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

    def get_sessions(self, limit: int = 10) -> List[dict]:
        """Buscar multiplas sessoes."""
        response = requests.get(
            f"{self.base_url}/sessions",
            headers=self._headers(),
            params={"limit": limit},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("items", [])

    def get_local_entries(self, limit: int = 10) -> List[dict]:
        """Buscar entradas locais do diario."""
        entries_path = self.diary_path / "data" / "entries"
        if not entries_path.exists():
            return []

        entries = []
        for entry_file in sorted(entries_path.glob("*.json"), reverse=True)[:limit]:
            try:
                with open(entry_file) as f:
                    entries.append(json.load(f))
            except:
                pass
        return entries

    def get_player_data(self, user_id: int) -> dict:
        """Carregar dados do jogador (XP, nivel, conquistas)."""
        player_file = self.diary_path / "players" / f"{user_id}.json"
        if player_file.exists():
            with open(player_file) as f:
                return json.load(f)
        return {
            "user_id": user_id,
            "xp": 0,
            "level": 1,
            "class": "NOVATO",
            "achievements": [],
            "mood_history": [],
            "created_at": datetime.now().isoformat()
        }

    def save_player_data(self, user_id: int, data: dict) -> None:
        """Salvar dados do jogador."""
        player_dir = self.diary_path / "players"
        player_dir.mkdir(parents=True, exist_ok=True)
        player_file = player_dir / f"{user_id}.json"
        with open(player_file, "w") as f:
            json.dump(data, f, indent=2)

    def add_xp(self, user_id: int, amount: int, reason: str) -> dict:
        """Adicionar XP ao jogador."""
        data = self.get_player_data(user_id)
        data["xp"] += amount

        # Check level up (100 XP per level)
        new_level = (data["xp"] // 100) + 1
        level_up = new_level > data["level"]
        data["level"] = new_level

        self.save_player_data(user_id, data)
        return {"xp_gained": amount, "total_xp": data["xp"], "level": new_level, "level_up": level_up}

    def record_mood(self, user_id: int, mood: str, energy: int = 5, note: str = "") -> dict:
        """Registrar humor do jogador."""
        data = self.get_player_data(user_id)

        mood_entry = {
            "timestamp": datetime.now().isoformat(),
            "mood": mood,
            "energy": energy,
            "note": note
        }

        if "mood_history" not in data:
            data["mood_history"] = []
        data["mood_history"].append(mood_entry)

        # Keep last 100 entries
        data["mood_history"] = data["mood_history"][-100:]

        self.save_player_data(user_id, data)
        return mood_entry

    def unlock_achievement(self, user_id: int, achievement_id: str) -> Optional[dict]:
        """Desbloquear conquista."""
        if achievement_id not in ACHIEVEMENTS:
            return None

        data = self.get_player_data(user_id)

        if achievement_id in data.get("achievements", []):
            return None  # Already unlocked

        achievement = ACHIEVEMENTS[achievement_id]

        if "achievements" not in data:
            data["achievements"] = []
        data["achievements"].append(achievement_id)

        # Add XP
        data["xp"] += achievement["xp"]

        self.save_player_data(user_id, data)
        return achievement


# ===========================================================================
# HANDLERS RPG
# ===========================================================================

class RPGHandlers:
    """Handlers epicos estilo RPG para o DiaryMCP."""

    def __init__(self, client: RPGOrchestratorClient):
        self.client = client

    # -----------------------------------------------------------------------
    # MENU PRINCIPAL
    # -----------------------------------------------------------------------

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Menu principal epico."""
        user = update.effective_user
        player = self.client.get_player_data(user.id)

        welcome = random.choice(WELCOME_MESSAGES).format(name=user.first_name)

        # Calculate class emoji
        dev_class = player.get("class", "NOVATO")
        class_info = DevClass[dev_class].value

        message = f"""
{welcome}

{'='*40}
     DIARYMCP - A JORNADA
{'='*40}

 **{user.first_name}**
 Classe: {class_info[1]} {class_info[0]}
 Nivel: {player['level']} | XP: {player['xp']}/{player['level']*100}
{'='*40}

 **COMANDOS DISPONIVEIS**

 /quest - Ver missoes ativas
 /capture - Capturar sessao agora
 /agents - Consultar os 4 Agentes
 /search <texto> - Busca Semantica
 /journal - Diario pessoal
 /stats - Suas estatisticas
 /achievements - Conquistas
 /timeline - Timeline de hoje
 /oracle - Pedir insight ao Oraculo

{'='*40}
 "O codigo revela quem voce e"
{'='*40}
"""

        keyboard = [
            [
                InlineKeyboardButton(" Capturar", callback_data="capture"),
                InlineKeyboardButton(" Agentes", callback_data="agents"),
            ],
            [
                InlineKeyboardButton(" Buscar", callback_data="search"),
                InlineKeyboardButton(" Diario", callback_data="journal"),
            ],
            [
                InlineKeyboardButton(" Stats", callback_data="stats"),
                InlineKeyboardButton(" Conquistas", callback_data="achievements"),
            ],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # MISSOES / QUESTS
    # -----------------------------------------------------------------------

    async def quest(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ver missoes ativas baseadas no estado atual."""
        user = update.effective_user
        player = self.client.get_player_data(user.id)

        # Gerar missoes dinamicas
        quests = self._generate_quests(player)

        message = """
{'='*40}
     MISSOES ATIVAS
{'='*40}

"""
        for i, quest in enumerate(quests, 1):
            status = "" if quest["completed"] else ""
            message += f"{status} **{quest['name']}**\n"
            message += f"   {quest['description']}\n"
            message += f"    Recompensa: {quest['xp']} XP\n\n"

        message += """
{'='*40}
 Complete missoes para ganhar XP e
 desbloquear conquistas!
{'='*40}
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    def _generate_quests(self, player: dict) -> List[dict]:
        """Gerar missoes baseadas no estado do jogador."""
        quests = []

        # Quest: Primeiro commit do dia
        quests.append({
            "name": "Primeiro Passo",
            "description": "Faca seu primeiro commit de hoje",
            "xp": 25,
            "completed": False
        })

        # Quest: Registrar humor
        today_moods = [m for m in player.get("mood_history", [])
                       if m["timestamp"].startswith(datetime.now().strftime("%Y-%m-%d"))]
        quests.append({
            "name": "Auto-Conhecimento",
            "description": "Registre seu humor hoje (/mood)",
            "xp": 15,
            "completed": len(today_moods) > 0
        })

        # Quest: Consultar agentes
        quests.append({
            "name": "Conselho dos Sabios",
            "description": "Consulte os 4 Agentes (/agents)",
            "xp": 20,
            "completed": False
        })

        # Quest: Fazer busca semantica
        quests.append({
            "name": "Arqueologia Digital",
            "description": "Faca uma busca semantica (/search)",
            "xp": 30,
            "completed": False
        })

        return quests

    # -----------------------------------------------------------------------
    # CAPTURA MANUAL
    # -----------------------------------------------------------------------

    async def capture(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Capturar sessao manualmente."""
        user = update.effective_user

        await update.message.reply_text(" Iniciando captura...")

        try:
            # Tentar executar captura local
            import subprocess
            result = subprocess.run(
                [str(self.client.diary_path.parent / "local" / "scripts" / "capture.sh")],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode == 0:
                response = random.choice(CAPTURE_MESSAGES)

                # Award XP
                xp_result = self.client.add_xp(user.id, 10, "manual_capture")

                message = f"""
{response}

 +{xp_result['xp_gained']} XP

 Use /agents para ver as analises
 Use /last para ver a ultima captura
"""
                if xp_result.get("level_up"):
                    message += f"\n **LEVEL UP!** Voce agora e nivel {xp_result['level']}!"

            else:
                message = f" Falha na captura:\n```{result.stderr[:200]}```"

        except Exception as e:
            message = f" Erro ao capturar: {str(e)[:100]}"

        await update.message.reply_text(message, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # CONSULTAR AGENTES
    # -----------------------------------------------------------------------

    async def agents(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Consultar os 4 agentes sobre a ultima sessao."""
        user = update.effective_user

        await update.message.reply_text(" Consultando o Conselho dos 4 Agentes...")

        try:
            session = self.client.latest_session()

            if not session:
                await update.message.reply_text(" Nenhuma sessao encontrada. Use /capture primeiro!")
                return

            # Award XP for consulting
            self.client.add_xp(user.id, 5, "consult_agents")

            message = self._format_agents_response(session)

        except requests.RequestException as e:
            message = f" O oraculo esta indisponivel: {str(e)[:100]}"

        await update.message.reply_text(message, parse_mode="Markdown")

    def _format_agents_response(self, session: dict) -> str:
        """Formatar resposta dos agentes de forma epica."""

        consensus = session.get("consensus_result", {})
        agent_results = session.get("agent_results", {})

        message = f"""
{'='*40}
   CONSELHO DOS 4 AGENTES
{'='*40}

 **ARQUITETO** (Estrutura)
{self._get_agent_verdict(agent_results.get("architect", {}))}

 **CODE REVIEWER** (Qualidade)
{self._get_agent_verdict(agent_results.get("code_reviewer", {}))}

 **STORYTELLER** (Narrativa)
{self._get_agent_verdict(agent_results.get("storyteller", {}))}

 **CONNECTOR** (Conexoes)
{self._get_agent_verdict(agent_results.get("connector", {}))}

{'='*40}
 **CONSENSO BIZANTINO**
{'='*40}

{self._format_consensus(consensus)}
"""
        return message

    def _get_agent_verdict(self, agent_data: dict) -> str:
        """Extrair veredito de um agente."""
        if not agent_data:
            return "   (Aguardando analise...)"

        # Tentar extrair resumo
        analysis = agent_data.get("analysis", agent_data.get("result", {}))
        if isinstance(analysis, str):
            return f"   {analysis[:150]}..."
        elif isinstance(analysis, dict):
            summary = analysis.get("summary", analysis.get("narrative", ""))
            if summary:
                return f"   {summary[:150]}..."

        return "   Analise concluida."

    def _format_consensus(self, consensus: dict) -> str:
        """Formatar consenso bizantino."""
        if not consensus:
            return " Consenso ainda nao alcancado."

        score = consensus.get("confidence_score", consensus.get("agreement_score", 0))

        # Emojis baseados no score
        if score >= 0.9:
            emoji = ""
            status = "CONSENSO UNANIME!"
        elif score >= 0.75:
            emoji = ""
            status = "Forte acordo"
        elif score >= 0.66:
            emoji = ""
            status = "Acordo alcancado"
        else:
            emoji = ""
            status = "Divergencias detectadas"

        narrative = consensus.get("narrative", {})
        technical = narrative.get("technical", "")[:200] if isinstance(narrative, dict) else str(narrative)[:200]

        risks = consensus.get("risks", [])
        risk_text = ""
        if risks and len(risks) > 0:
            risk_text = f"\n Riscos: {len(risks)} identificados"

        return f"""
{emoji} **{status}** (Score: {score:.0%})

{technical}...
{risk_text}
"""

    # -----------------------------------------------------------------------
    # BUSCA SEMANTICA
    # -----------------------------------------------------------------------

    async def search(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Busca semantica no historico."""
        user = update.effective_user
        query = " ".join(context.args) if context.args else None

        if not query:
            await update.message.reply_text("""
 **BUSCA SEMANTICA**

Uso: `/search <sua pergunta>`

Exemplos:
 `/search mudancas no gitignore`
 `/search quando corrigi bugs de auth`
 `/search refatoracao do indexer`
 `/search commits de ontem`

A busca usa IA para encontrar commits
semanticamente relacionados!
""", parse_mode="Markdown")
            return

        await update.message.reply_text(f" Buscando: _{query}_...", parse_mode="Markdown")

        try:
            # Tentar busca local
            import subprocess
            search_script = self.client.diary_path.parent / "local" / "scripts" / "search.sh"

            if search_script.exists():
                result = subprocess.run(
                    [str(search_script), query],
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                if result.returncode == 0 and result.stdout.strip():
                    # Award XP
                    self.client.add_xp(user.id, 5, "semantic_search")

                    message = f"""
 **RESULTADOS DA BUSCA**

Query: _{query}_

```
{result.stdout[:1500]}
```
"""
                else:
                    message = f" Nenhum resultado para: {query}"
            else:
                message = " Script de busca nao encontrado. Execute a instalacao completa."

        except Exception as e:
            message = f" Erro na busca: {str(e)[:100]}"

        await update.message.reply_text(message, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # DIARIO PESSOAL
    # -----------------------------------------------------------------------

    async def journal(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Menu do diario pessoal."""
        keyboard = [
            [
                InlineKeyboardButton(" Humor", callback_data="mood"),
                InlineKeyboardButton(" Energia", callback_data="energy"),
            ],
            [
                InlineKeyboardButton(" Desafio", callback_data="challenge"),
                InlineKeyboardButton(" Vitoria", callback_data="win"),
            ],
            [
                InlineKeyboardButton(" Historico", callback_data="mood_history"),
            ],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        message = """
{'='*40}
   DIARIO PESSOAL
{'='*40}

Registre seu estado para correlacionar
com sua produtividade de codigo!

 `/mood <estado>` - Registrar humor
   Estados: happy, focused, tired,
   anxious, excited, stressed, neutral

 `/energy <1-10>` - Nivel de energia

 `/challenge <texto>` - Desafio do momento

 `/win <texto>` - Vitoria do dia!

{'='*40}
 "Conhece-te a ti mesmo" - Oraculo
{'='*40}
"""
        await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="Markdown")

    async def mood(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Registrar humor."""
        user = update.effective_user

        if not context.args:
            await update.message.reply_text("""
 **REGISTRAR HUMOR**

Uso: `/mood <estado>`

Estados disponiveis:
 happy - Feliz
 focused - Focado
 tired - Cansado
 anxious - Ansioso
 excited - Empolgado
 stressed - Estressado
 neutral - Neutro

Exemplo: `/mood focused`
""", parse_mode="Markdown")
            return

        mood = context.args[0].lower()
        valid_moods = ["happy", "focused", "tired", "anxious", "excited", "stressed", "neutral"]

        if mood not in valid_moods:
            await update.message.reply_text(f" Humor invalido. Use: {', '.join(valid_moods)}")
            return

        # Registrar
        self.client.record_mood(user.id, mood)

        # Resposta epica
        response = MOOD_RESPONSES.get(mood, " Humor registrado!")

        # XP
        xp_result = self.client.add_xp(user.id, 10, "mood_recorded")

        message = f"""
{response}

 Humor registrado: **{mood}**
 +{xp_result['xp_gained']} XP

Use `/journal` para ver seu historico!
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    async def energy(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Registrar energia."""
        user = update.effective_user

        if not context.args:
            await update.message.reply_text("""
 **REGISTRAR ENERGIA**

Uso: `/energy <1-10>`

Escala:
 1-3: Baixa energia
 4-6: Energia media
 7-9: Alta energia
  10: ULTRA INSTINTO!

Exemplo: `/energy 7`
""", parse_mode="Markdown")
            return

        try:
            energy = int(context.args[0])
            if not 1 <= energy <= 10:
                raise ValueError()
        except:
            await update.message.reply_text(" Energia deve ser um numero de 1 a 10!")
            return

        # Registrar
        player = self.client.get_player_data(user.id)
        self.client.record_mood(user.id, player.get("last_mood", "neutral"), energy)

        # Mensagem baseada na energia
        if energy >= 9:
            msg = " ENERGIA MAXIMA! Voce esta imparavel!"
        elif energy >= 7:
            msg = " Boa energia! Otimo momento para coding!"
        elif energy >= 4:
            msg = " Energia estavel. Foco no essencial."
        else:
            msg = " Energia baixa. Considere uma pausa."

        xp_result = self.client.add_xp(user.id, 5, "energy_recorded")

        message = f"""
{msg}

 Energia registrada: **{energy}/10**
 +{xp_result['xp_gained']} XP
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    async def challenge(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Registrar desafio."""
        user = update.effective_user

        if not context.args:
            await update.message.reply_text("""
 **REGISTRAR DESAFIO**

Uso: `/challenge <descricao>`

Exemplo:
`/challenge dificuldade de concentracao hoje`
`/challenge arquitetura complexa no novo modulo`

Desafios sao correlacionados com seus
commits para identificar padroes!
""", parse_mode="Markdown")
            return

        challenge_text = " ".join(context.args)

        # Salvar como nota especial
        player = self.client.get_player_data(user.id)
        if "challenges" not in player:
            player["challenges"] = []

        player["challenges"].append({
            "timestamp": datetime.now().isoformat(),
            "text": challenge_text
        })
        player["challenges"] = player["challenges"][-50:]  # Keep last 50

        self.client.save_player_data(user.id, player)

        xp_result = self.client.add_xp(user.id, 15, "challenge_recorded")

        message = f"""
 **DESAFIO REGISTRADO**

_{challenge_text}_

 Enfrente-o com coragem!
 +{xp_result['xp_gained']} XP

"Todo bug e uma licao disfarrcada"
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    async def win(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Registrar vitoria."""
        user = update.effective_user

        if not context.args:
            await update.message.reply_text("""
 **REGISTRAR VITORIA**

Uso: `/win <descricao>`

Exemplo:
`/win finalmente resolvi o bug de auth!`
`/win deploy sem erros!`

Celebre suas conquistas!
""", parse_mode="Markdown")
            return

        win_text = " ".join(context.args)

        # Salvar
        player = self.client.get_player_data(user.id)
        if "wins" not in player:
            player["wins"] = []

        player["wins"].append({
            "timestamp": datetime.now().isoformat(),
            "text": win_text
        })
        player["wins"] = player["wins"][-50:]

        self.client.save_player_data(user.id, player)

        xp_result = self.client.add_xp(user.id, 25, "win_recorded")

        # Mensagem epica
        celebrations = [
            "GLORIOSO!",
            "LENDARIO!",
            "EPICO!",
            "MAGNIFICO!",
            "ESPLENDIDO!"
        ]

        message = f"""


 **{random.choice(celebrations)}**

_{win_text}_

 Voce e uma maquina de conquistas!
 +{xp_result['xp_gained']} XP

{'*'*30}
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # ESTATISTICAS
    # -----------------------------------------------------------------------

    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ver estatisticas do jogador."""
        user = update.effective_user
        player = self.client.get_player_data(user.id)

        # Calcular estatisticas
        total_moods = len(player.get("mood_history", []))
        total_challenges = len(player.get("challenges", []))
        total_wins = len(player.get("wins", []))
        total_achievements = len(player.get("achievements", []))

        # Classe
        dev_class = player.get("class", "NOVATO")
        class_info = DevClass[dev_class].value

        # Barra de XP
        xp = player.get("xp", 0)
        level = player.get("level", 1)
        xp_for_level = level * 100
        xp_in_level = xp % 100
        progress = int((xp_in_level / 100) * 20)
        xp_bar = "" * progress + "" * (20 - progress)

        message = f"""
{'='*40}
   ESTATISTICAS DO GUERREIRO
{'='*40}

 **{user.first_name}**
 Classe: {class_info[1]} {class_info[0]}

 **PROGRESSO**
 Nivel: {level}
 XP: {xp_in_level}/100
 [{xp_bar}]

 **REGISTROS**
 {total_moods} Humores registrados
 {total_challenges} Desafios enfrentados
 {total_wins} Vitorias celebradas

 **CONQUISTAS**
 {total_achievements}/{len(ACHIEVEMENTS)} desbloqueadas

{'='*40}

Use /achievements para ver detalhes!
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # CONQUISTAS
    # -----------------------------------------------------------------------

    async def achievements(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ver conquistas."""
        user = update.effective_user
        player = self.client.get_player_data(user.id)

        unlocked = player.get("achievements", [])

        message = f"""
{'='*40}
     GALERIA DE CONQUISTAS
{'='*40}

"""
        for ach_id, ach in ACHIEVEMENTS.items():
            if ach_id in unlocked:
                status = ""
                message += f"{status} {ach['emoji']} **{ach['name']}**\n"
                message += f"   _{ach['desc']}_\n"
                message += f"    +{ach['xp']} XP\n\n"
            else:
                message += f" **???**\n"
                message += f"   _???_\n\n"

        message += f"""
{'='*40}
 {len(unlocked)}/{len(ACHIEVEMENTS)} Conquistas
{'='*40}
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # TIMELINE
    # -----------------------------------------------------------------------

    async def timeline(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ver timeline de hoje."""
        user = update.effective_user
        player = self.client.get_player_data(user.id)

        today = datetime.now().strftime("%Y-%m-%d")

        # Coletar eventos de hoje
        events = []

        # Moods de hoje
        for mood in player.get("mood_history", []):
            if mood["timestamp"].startswith(today):
                events.append({
                    "time": mood["timestamp"][11:16],
                    "type": "mood",
                    "emoji": "",
                    "text": f"Humor: {mood['mood']}"
                })

        # Challenges de hoje
        for ch in player.get("challenges", []):
            if ch["timestamp"].startswith(today):
                events.append({
                    "time": ch["timestamp"][11:16],
                    "type": "challenge",
                    "emoji": "",
                    "text": f"Desafio: {ch['text'][:30]}..."
                })

        # Wins de hoje
        for win in player.get("wins", []):
            if win["timestamp"].startswith(today):
                events.append({
                    "time": win["timestamp"][11:16],
                    "type": "win",
                    "emoji": "",
                    "text": f"Vitoria: {win['text'][:30]}..."
                })

        # Ordenar por tempo
        events.sort(key=lambda x: x["time"])

        message = f"""
{'='*40}
   TIMELINE - {today}
{'='*40}

"""
        if events:
            for event in events:
                message += f"{event['emoji']} **{event['time']}** {event['text']}\n"
        else:
            message += "_Nenhum evento registrado hoje._\n"
            message += "\nComece registrando seu /mood!"

        message += f"""

{'='*40}
 Dica: Registre ao longo do dia para
 correlacionar com seus commits!
{'='*40}
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # ORACULO (INSIGHT ALEATORIO)
    # -----------------------------------------------------------------------

    async def oracle(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Pedir insight ao oraculo."""
        user = update.effective_user
        player = self.client.get_player_data(user.id)

        insights = [
            "O melhor momento para refatorar foi ontem. O segundo melhor e agora.",
            "Um commit pequeno vale mais que um PR gigante nunca mergeado.",
            "Seus testes nao mentem. Seus estimates, sim.",
            "O bug que voce ignora hoje sera o incidente de amanha.",
            "Codigo sem testes e como casa sem fundacao.",
            "A documentacao que voce nao escreve sera a que voce mais precisa.",
            "Debug e como ser detetive num crime que voce cometeu.",
            "O melhor codigo e aquele que voce nao precisa escrever.",
            "Toda feature 'simples' esconde complexidade.",
            "Seu eu de 6 meses atras era um junior. Tenha paciencia.",
            "Coffee-driven development tem seus limites.",
            "O codigo perfeito e inimigo do codigo pronto.",
            "Commits frequentes sao como saves em jogos de RPG.",
            "A melhor otimizacao e nao fazer o trabalho desnecessario.",
            "Pair programming: duas cabecas bugam melhor que uma.",
        ]

        # Insight baseado no estado do jogador
        moods = player.get("mood_history", [])
        if moods:
            last_mood = moods[-1].get("mood", "neutral")
            if last_mood == "tired":
                insights.append("Descanso e parte do trabalho. Va dormir.")
            elif last_mood == "anxious":
                insights.append("Respire. O deadline nao vale sua saude.")
            elif last_mood == "excited":
                insights.append("Use essa energia! Mas nao esqueca os testes.")

        insight = random.choice(insights)

        # XP por consultar
        self.client.add_xp(user.id, 3, "oracle_consulted")

        message = f"""


 **O ORACULO FALA:**

_{insight}_



 +3 XP pela busca de sabedoria
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # ULTIMA SESSAO
    # -----------------------------------------------------------------------

    async def last(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ver ultima sessao capturada."""
        try:
            session = self.client.latest_session()

            if not session:
                await update.message.reply_text(" Nenhuma sessao encontrada ainda. Use /capture!")
                return

            # Formatar resumo
            session_hash = session.get("session_hash", "???")[:8]
            timestamp = session.get("timestamp", session.get("created_at", "???"))

            git = session.get("git", session.get("context", {}).get("git_info", {}))
            branch = git.get("branch", "???")
            commit_msg = git.get("message", git.get("commit_message", "???"))[:50]

            message = f"""
 **ULTIMA SESSAO**

 Hash: `{session_hash}`
 Quando: {timestamp[:19] if timestamp else '???'}
 Branch: {branch}

 **Commit:**
_{commit_msg}_

Use /agents para ver analises completas!
"""
            await update.message.reply_text(message, parse_mode="Markdown")

        except Exception as e:
            await update.message.reply_text(f" Erro: {str(e)[:100]}")

    # -----------------------------------------------------------------------
    # STATUS DO SISTEMA
    # -----------------------------------------------------------------------

    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ver status do sistema."""
        checks = []

        # Check orquestrador
        try:
            health = self.client.health()
            checks.append((" Orquestrador", "Online", health.get("version", "?")))
        except:
            checks.append((" Orquestrador", "Offline", "-"))

        # Check diretorio local
        if self.client.diary_path.exists():
            entries = list((self.client.diary_path / "data" / "entries").glob("*.json"))
            checks.append((" Capturas Locais", f"{len(entries)} entradas", "-"))
        else:
            checks.append((" Capturas Locais", "Nao configurado", "-"))

        # Check busca
        search_db = self.client.diary_path / "search" / "entries.db"
        if search_db.exists():
            checks.append((" Busca Semantica", "Indexada", "-"))
        else:
            checks.append((" Busca Semantica", "Nao indexada", "-"))

        message = f"""
{'='*40}
   STATUS DO SISTEMA
{'='*40}

"""
        for emoji, name, status in checks:
            message += f"{emoji} **{name}**: {status}\n"

        message += f"""
{'='*40}
 DiaryMCP v2.1 - A Jornada
{'='*40}
"""
        await update.message.reply_text(message, parse_mode="Markdown")
