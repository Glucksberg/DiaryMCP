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
    # -------------------------------------------------------------------------
    # CONQUISTAS ORIGINAIS
    # -------------------------------------------------------------------------
    "first_blood": {
        "name": "First Blood",
        "emoji": "🩸",
        "desc": "Primeiro commit capturado",
        "xp": 50
    },
    "serial_committer": {
        "name": "Serial Committer",
        "emoji": "⚡",
        "desc": "10 commits em um dia",
        "xp": 100
    },
    "bug_slayer": {
        "name": "Bug Slayer",
        "emoji": "🐛",
        "desc": "5 commits de fix seguidos",
        "xp": 150
    },
    "night_owl": {
        "name": "Night Owl",
        "emoji": "🦉",
        "desc": "Commit apos meia-noite",
        "xp": 75
    },
    "early_bird": {
        "name": "Early Bird",
        "emoji": "🐦",
        "desc": "Commit antes das 7am",
        "xp": 75
    },
    "test_champion": {
        "name": "Test Champion",
        "emoji": "🏆",
        "desc": "100% de testes passando",
        "xp": 200
    },
    "doc_hero": {
        "name": "Documentation Hero",
        "emoji": "📚",
        "desc": "Commit com docs detalhadas",
        "xp": 100
    },
    "refactor_master": {
        "name": "Refactor Master",
        "emoji": "🔧",
        "desc": "Refactor sem quebrar testes",
        "xp": 250
    },
    "streak_warrior": {
        "name": "Streak Warrior",
        "emoji": "🔥",
        "desc": "7 dias consecutivos de commits",
        "xp": 300
    },
    "mood_consistency": {
        "name": "Mood Consistency",
        "emoji": "🎭",
        "desc": "Registrou humor por 7 dias",
        "xp": 150
    },
    "self_aware": {
        "name": "Self Aware",
        "emoji": "🧠",
        "desc": "Correlacionou mood com produtividade",
        "xp": 200
    },
    "consensus_reached": {
        "name": "Consensus Reached",
        "emoji": "🤝",
        "desc": "Todos os 4 agentes concordaram",
        "xp": 100
    },
    "legendary_commit": {
        "name": "Legendary Commit",
        "emoji": "⭐",
        "desc": "Score 9.5+ dos agentes",
        "xp": 500
    },

    # -------------------------------------------------------------------------
    # QUEST BADGES - Com imagens especiais
    # -------------------------------------------------------------------------
    "explorer": {
        "name": "Explorer",
        "emoji": "🗺️",
        "desc": "Usou 5+ comandos diferentes do bot",
        "xp": 100,
        "badge": "Explorer RPG Badge Design.png",
        "criteria": {"commands_used": 5}
    },
    "git_wizard": {
        "name": "Git Wizard",
        "emoji": "🧙",
        "desc": "30 ações Git ou atividade em 10 dias",
        "xp": 200,
        "badge": "GIT WIZARD Emblem.png",
        "criteria": {"git_actions": 30, "git_days": 10}
    },
    "commit_master": {
        "name": "Commit Master",
        "emoji": "👑",
        "desc": "100+ commits registrados",
        "xp": 300,
        "badge": "Master of Commits Emblem.png",
        "criteria": {"total_commits": 100}
    },
    "stash_swift": {
        "name": "Stash Swift",
        "emoji": "📦",
        "desc": "Usou git stash 5 vezes",
        "xp": 150,
        "badge": "Stash Swift Emblem.png",
        "criteria": {"stash_count": 5}
    },
    "branch_summoner": {
        "name": "Branch Summoner",
        "emoji": "🌿",
        "desc": "Criou 5+ branches novas",
        "xp": 150,
        "badge": "Branch Summoner Emblem.png",
        "criteria": {"branches_created": 5}
    },
    "branch_shifter": {
        "name": "Branch Shifter",
        "emoji": "🔀",
        "desc": "Trocou de branch 10+ vezes",
        "xp": 150,
        "badge": "Branch Shifter Emblem.png",
        "criteria": {"branch_switches": 10}
    },
    "timeline_chronicler": {
        "name": "Timeline Chronicler",
        "emoji": "📜",
        "desc": "/timeline em 5 dias + 2 vitórias",
        "xp": 200,
        "badge": "Timeline Chronicler Crest.png",
        "criteria": {"timeline_days": 5, "wins": 2}
    },
    "energy_gauger": {
        "name": "Energy Gauger",
        "emoji": "⚡",
        "desc": "/energy 10x em 3+ dias diferentes",
        "xp": 150,
        "badge": "Magical Energy Gauge Emblem.png",
        "criteria": {"energy_count": 10, "energy_days": 3}
    },
    "victory_tally": {
        "name": "Victory Tally",
        "emoji": "🏅",
        "desc": "10+ vitórias únicas com /win",
        "xp": 250,
        "badge": "Victory Tally Badge Emblem.png",
        "criteria": {"unique_wins": 10}
    },
    "mood_tracker": {
        "name": "Mood Tracker",
        "emoji": "🎨",
        "desc": "/mood 15x com 4+ humores diferentes",
        "xp": 200,
        "badge": "Mood Tracker Emblem.png",
        "criteria": {"mood_count": 15, "mood_variety": 4}
    },
    "energy_scribe": {
        "name": "Energy Scribe",
        "emoji": "📊",
        "desc": "/energy em 7 dias diferentes",
        "xp": 200,
        "badge": "Energy Scribe Shield of Wisdom.png",
        "criteria": {"energy_days": 7}
    },
    "mood_keeper": {
        "name": "Mood Keeper",
        "emoji": "💫",
        "desc": "/mood em 5 dias diferentes",
        "xp": 150,
        "badge": "Mood Keeper Emblem.png",
        "criteria": {"mood_days": 5}
    },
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

    def record_daily_action(self, user_id: int, action: str) -> None:
        """Registrar acao diaria para tracking de quests."""
        data = self.get_player_data(user_id)
        today = datetime.now().strftime("%Y-%m-%d")

        if "daily_actions" not in data:
            data["daily_actions"] = {}

        if today not in data["daily_actions"]:
            data["daily_actions"][today] = []

        if action not in data["daily_actions"][today]:
            data["daily_actions"][today].append(action)

        # Limpar dias antigos (manter apenas ultimos 7 dias)
        cutoff = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        data["daily_actions"] = {
            k: v for k, v in data["daily_actions"].items() if k >= cutoff
        }

        self.save_player_data(user_id, data)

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

    def track_command(self, user_id: int, command: str) -> None:
        """Registra uso de um comando para tracking de Explorer badge."""
        data = self.get_player_data(user_id)

        if "commands_used" not in data:
            data["commands_used"] = []

        if command not in data["commands_used"]:
            data["commands_used"].append(command)
            self.save_player_data(user_id, data)

    def record_win(self, user_id: int, description: str) -> dict:
        """Registra uma vitória."""
        data = self.get_player_data(user_id)

        win_entry = {
            "timestamp": datetime.now().isoformat(),
            "description": description
        }

        if "wins" not in data:
            data["wins"] = []
        data["wins"].append(win_entry)

        self.save_player_data(user_id, data)
        return win_entry

    def record_energy(self, user_id: int, level: int, note: str = "") -> dict:
        """Registra nível de energia."""
        data = self.get_player_data(user_id)

        energy_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "note": note
        }

        if "energy_history" not in data:
            data["energy_history"] = []
        data["energy_history"].append(energy_entry)

        # Keep last 100 entries
        data["energy_history"] = data["energy_history"][-100:]

        self.save_player_data(user_id, data)
        return energy_entry

    def track_timeline_use(self, user_id: int) -> None:
        """Registra uso do /timeline."""
        data = self.get_player_data(user_id)
        today = datetime.now().strftime("%Y-%m-%d")

        if "timeline_days" not in data:
            data["timeline_days"] = []

        if today not in data["timeline_days"]:
            data["timeline_days"].append(today)
            # Keep last 30 days
            data["timeline_days"] = data["timeline_days"][-30:]
            self.save_player_data(user_id, data)

    def track_git_action(self, user_id: int, action_type: str) -> None:
        """Registra ação Git (commit, branch, stash, etc)."""
        data = self.get_player_data(user_id)
        today = datetime.now().strftime("%Y-%m-%d")

        if "git_stats" not in data:
            data["git_stats"] = {
                "total_commits": 0,
                "stash_count": 0,
                "branches_created": 0,
                "branch_switches": 0,
                "git_days": [],
                "total_actions": 0
            }

        stats = data["git_stats"]

        if action_type == "commit":
            stats["total_commits"] += 1
        elif action_type == "stash":
            stats["stash_count"] += 1
        elif action_type == "branch_create":
            stats["branches_created"] += 1
        elif action_type == "branch_switch":
            stats["branch_switches"] += 1

        stats["total_actions"] += 1

        if today not in stats["git_days"]:
            stats["git_days"].append(today)
            stats["git_days"] = stats["git_days"][-30:]  # Keep 30 days

        self.save_player_data(user_id, data)

    def check_quest_badges(self, user_id: int) -> List[dict]:
        """
        Verifica e desbloqueia quest badges baseado nos critérios.
        Retorna lista de badges recém-desbloqueados.
        """
        data = self.get_player_data(user_id)
        unlocked = data.get("achievements", [])
        newly_unlocked = []

        # Helper para contar dias únicos em uma lista de timestamps
        def count_unique_days(entries: List[dict], key: str = "timestamp") -> int:
            days = set()
            for entry in entries:
                ts = entry.get(key, "")
                if ts:
                    days.add(ts[:10])  # YYYY-MM-DD
            return len(days)

        # Explorer: 5+ comandos diferentes
        if "explorer" not in unlocked:
            commands = data.get("commands_used", [])
            if len(commands) >= 5:
                ach = self.unlock_achievement(user_id, "explorer")
                if ach:
                    newly_unlocked.append(ach)

        # Git Wizard: 30 ações Git OU 10 dias de atividade
        if "git_wizard" not in unlocked:
            git_stats = data.get("git_stats", {})
            if git_stats.get("total_actions", 0) >= 30 or len(git_stats.get("git_days", [])) >= 10:
                ach = self.unlock_achievement(user_id, "git_wizard")
                if ach:
                    newly_unlocked.append(ach)

        # Commit Master: 100+ commits
        if "commit_master" not in unlocked:
            git_stats = data.get("git_stats", {})
            if git_stats.get("total_commits", 0) >= 100:
                ach = self.unlock_achievement(user_id, "commit_master")
                if ach:
                    newly_unlocked.append(ach)

        # Stash Swift: 5 stashes
        if "stash_swift" not in unlocked:
            git_stats = data.get("git_stats", {})
            if git_stats.get("stash_count", 0) >= 5:
                ach = self.unlock_achievement(user_id, "stash_swift")
                if ach:
                    newly_unlocked.append(ach)

        # Branch Summoner: 5+ branches criadas
        if "branch_summoner" not in unlocked:
            git_stats = data.get("git_stats", {})
            if git_stats.get("branches_created", 0) >= 5:
                ach = self.unlock_achievement(user_id, "branch_summoner")
                if ach:
                    newly_unlocked.append(ach)

        # Branch Shifter: 10+ trocas de branch
        if "branch_shifter" not in unlocked:
            git_stats = data.get("git_stats", {})
            if git_stats.get("branch_switches", 0) >= 10:
                ach = self.unlock_achievement(user_id, "branch_shifter")
                if ach:
                    newly_unlocked.append(ach)

        # Timeline Chronicler: /timeline 5 dias + 2 wins
        if "timeline_chronicler" not in unlocked:
            timeline_days = len(data.get("timeline_days", []))
            wins_count = len(data.get("wins", []))
            if timeline_days >= 5 and wins_count >= 2:
                ach = self.unlock_achievement(user_id, "timeline_chronicler")
                if ach:
                    newly_unlocked.append(ach)

        # Energy Gauger: /energy 10x em 3+ dias
        if "energy_gauger" not in unlocked:
            energy_history = data.get("energy_history", [])
            energy_days = count_unique_days(energy_history)
            if len(energy_history) >= 10 and energy_days >= 3:
                ach = self.unlock_achievement(user_id, "energy_gauger")
                if ach:
                    newly_unlocked.append(ach)

        # Victory Tally: 10+ vitórias únicas
        if "victory_tally" not in unlocked:
            wins = data.get("wins", [])
            unique_wins = set(w.get("description", "") for w in wins)
            if len(unique_wins) >= 10:
                ach = self.unlock_achievement(user_id, "victory_tally")
                if ach:
                    newly_unlocked.append(ach)

        # Mood Tracker: /mood 15x com 4+ humores diferentes
        if "mood_tracker" not in unlocked:
            mood_history = data.get("mood_history", [])
            unique_moods = set(m.get("mood", "") for m in mood_history)
            if len(mood_history) >= 15 and len(unique_moods) >= 4:
                ach = self.unlock_achievement(user_id, "mood_tracker")
                if ach:
                    newly_unlocked.append(ach)

        # Energy Scribe: /energy em 7 dias diferentes
        if "energy_scribe" not in unlocked:
            energy_history = data.get("energy_history", [])
            energy_days = count_unique_days(energy_history)
            if energy_days >= 7:
                ach = self.unlock_achievement(user_id, "energy_scribe")
                if ach:
                    newly_unlocked.append(ach)

        # Mood Keeper: /mood em 5 dias diferentes
        if "mood_keeper" not in unlocked:
            mood_history = data.get("mood_history", [])
            mood_days = count_unique_days(mood_history)
            if mood_days >= 5:
                ach = self.unlock_achievement(user_id, "mood_keeper")
                if ach:
                    newly_unlocked.append(ach)

        return newly_unlocked


# ===========================================================================
# HANDLERS RPG
# ===========================================================================

class RPGHandlers:
    """Handlers epicos estilo RPG para o DiaryMCP."""

    def __init__(self, client: RPGOrchestratorClient):
        self.client = client
        self._session_manager = None  # Cache do SessionManager para /ask

    def _get_session_manager(self):
        """Obtém SessionManager com lazy loading."""
        if self._session_manager is None:
            import sys
            sys.path.insert(0, str(self.client.diary_path.parent))
            from cloud.agentic.session import SessionManager
            self._session_manager = SessionManager(self.client.diary_path)
        return self._session_manager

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

 **COMANDOS**

 /capture - Capturar sessao
 /agents - Consultar os 4 Agentes
 /ask <pergunta> - Perguntar aos Agentes
 /search <texto> - Busca Semantica
 /journal - Registrar no diario
 /quest - Missoes ativas
 /stats - Estatisticas
 /oracle - Insight do Oraculo

{'='*40}
 "O codigo revela quem voce e"
{'='*40}
"""

        await update.message.reply_text(message, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # MISSOES / QUESTS
    # -----------------------------------------------------------------------

    async def quest(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ver missoes ativas baseadas no estado atual."""
        user = update.effective_user
        self.client.track_command(user.id, "quest")
        player = self.client.get_player_data(user.id)

        # Gerar missoes dinamicas
        quests = self._generate_quests(player)

        # Contar completas
        completed_count = sum(1 for q in quests if q["completed"])
        total_count = len(quests)

        message = f"""
{'='*40}
     MISSOES DO DIA ({completed_count}/{total_count})
{'='*40}

"""
        for quest in quests:
            if quest["completed"]:
                message += f"✅ ~~{quest['name']}~~ ✓\n"
                message += f"   +{quest['xp']} XP ganhos!\n\n"
            else:
                message += f"⬜ **{quest['name']}**\n"
                message += f"   {quest['description']}\n"
                message += f"   🎁 Recompensa: {quest['xp']} XP\n\n"

        message += f"""
{'='*40}
 Complete missoes para ganhar XP!
{'='*40}
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    def _generate_quests(self, player: dict) -> List[dict]:
        """Gerar missoes baseadas no estado do jogador."""
        today = datetime.now().strftime("%Y-%m-%d")
        today_actions = player.get("daily_actions", {}).get(today, [])

        quests = []

        # Quest: Primeiro commit/capture do dia
        has_capture = "capture" in today_actions
        quests.append({
            "name": "Primeiro Passo",
            "description": "Capture uma sessao hoje (/capture)",
            "xp": 25,
            "completed": has_capture
        })

        # Quest: Registrar humor
        today_moods = [m for m in player.get("mood_history", [])
                       if m.get("timestamp", "").startswith(today)]
        quests.append({
            "name": "Auto-Conhecimento",
            "description": "Registre seu humor hoje (/mood)",
            "xp": 15,
            "completed": len(today_moods) > 0
        })

        # Quest: Consultar agentes
        has_agents = "agents" in today_actions
        quests.append({
            "name": "Conselho dos Sabios",
            "description": "Consulte os 4 Agentes (/agents)",
            "xp": 20,
            "completed": has_agents
        })

        # Quest: Fazer busca semantica
        has_search = "search" in today_actions
        quests.append({
            "name": "Arqueologia Digital",
            "description": "Faca uma busca semantica (/search)",
            "xp": 30,
            "completed": has_search
        })

        return quests

    # -----------------------------------------------------------------------
    # CAPTURA MANUAL
    # -----------------------------------------------------------------------

    async def capture(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Capturar sessao manualmente."""
        user = update.effective_user
        self.client.track_command(user.id, "capture")

        await update.message.reply_text("📸 Iniciando captura...")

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

                # Award XP e registrar acao
                xp_result = self.client.add_xp(user.id, 10, "manual_capture")
                self.client.record_daily_action(user.id, "capture")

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
        self.client.track_command(user.id, "agents")

        await update.message.reply_text("🔮 Consultando o Conselho dos 4 Agentes...")

        try:
            session = self.client.latest_session()

            if not session:
                await update.message.reply_text(" Nenhuma sessao encontrada. Use /capture primeiro!")
                return

            # Award XP e registrar acao
            self.client.add_xp(user.id, 5, "consult_agents")
            self.client.record_daily_action(user.id, "agents")

            message = self._format_agents_response(session)

            # Botão para baixar análise completa
            session_hash = session.get("session", {}).get("metadata", {}).get("session_hash", "latest")
            keyboard = [[
                InlineKeyboardButton(" Baixar Análise Completa", callback_data=f"download_agents:{session_hash}")
            ]]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await update.message.reply_text(message, parse_mode="Markdown", reply_markup=reply_markup)
            return

        except requests.RequestException as e:
            message = f" O oraculo esta indisponivel: {str(e)[:100]}"

        await update.message.reply_text(message, parse_mode="Markdown")

    async def download_agents_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Callback para baixar análise completa dos agentes em Markdown."""
        query = update.callback_query
        await query.answer()

        try:
            # Buscar sessão
            session = self.client.latest_session()

            if not session:
                await query.message.reply_text(" Nenhuma sessao encontrada.")
                return

            # Gerar Markdown
            md_content = self._generate_analysis_markdown(session)

            # Criar arquivo MD
            import tempfile
            import os

            filename = f"diarymcp_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

            with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
                f.write(md_content)
                temp_path = f.name

            # Enviar arquivo
            with open(temp_path, 'rb') as f:
                await query.message.reply_document(
                    document=f,
                    filename=filename,
                    caption=" **Análise Completa do Conselho dos 4 Agentes**"
                )

            # Limpar arquivo temporário
            os.unlink(temp_path)

            # Award XP for downloading
            self.client.add_xp(query.from_user.id, 3, "download_analysis")

        except Exception as e:
            await query.message.reply_text(f" Erro ao gerar arquivo: {str(e)[:100]}")

    async def download_search_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Callback para baixar resultados da busca em Markdown."""
        query = update.callback_query
        await query.answer()

        try:
            # Recuperar resultados do contexto
            search_query = context.user_data.get('last_search_query', 'busca')
            results = context.user_data.get('last_search_results', [])

            if not results:
                await query.message.reply_text(" Nenhum resultado disponível. Faça uma nova busca.")
                return

            # Gerar Markdown
            md_content = self._generate_search_markdown(search_query, results)

            # Criar arquivo MD
            import tempfile
            import os

            filename = f"diarymcp_search_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

            with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
                f.write(md_content)
                temp_path = f.name

            # Enviar arquivo
            with open(temp_path, 'rb') as f:
                await query.message.reply_document(
                    document=f,
                    filename=filename,
                    caption=f" **Resultados: {search_query}** ({len(results)} encontrados)"
                )

            # Limpar arquivo temporário
            os.unlink(temp_path)

            # Award XP for downloading
            self.client.add_xp(query.from_user.id, 3, "download_search")

        except Exception as e:
            await query.message.reply_text(f" Erro ao gerar arquivo: {str(e)[:100]}")

    def _generate_search_markdown(self, query: str, results: list) -> str:
        """Gerar documento Markdown com resultados da busca."""
        timestamp = datetime.now().strftime("%d/%m/%Y às %H:%M")

        md = f"""#  Busca Semântica - DiaryMCP

**Data:** {timestamp}
**Query:** `{query}`
**Resultados:** {len(results)} encontrados

---

## Resumo Rápido

| # | Data | Branch | Mensagem | Similaridade |
|---|------|--------|----------|--------------|
"""
        # Tabela resumida
        for i, entry in enumerate(results, 1):
            date = entry.get('timestamp', '')[:10]
            branch = entry.get('branch', 'N/A')[:15]
            msg = entry.get('message', 'N/A')[:50].replace('|', '/')
            score = f"{entry['similarity_score'] * 100:.1f}%"
            md += f"| {i} | {date} | {branch} | {msg} | {score} |\n"

        md += "\n---\n\n## Detalhes Completos\n\n"

        # Detalhes de cada resultado
        for i, entry in enumerate(results, 1):
            score = entry['similarity_score'] * 100
            timestamp_entry = entry.get('timestamp', 'N/A')
            message = entry.get('message', 'N/A')
            branch = entry.get('branch', 'N/A')
            commit_hash = entry.get('commit_hash', 'N/A')[:8] if entry.get('commit_hash') else 'N/A'
            files_changed = entry.get('files_changed', 0)
            file_path = entry.get('file_path', 'N/A')
            preview = entry.get('preview', '')

            md += f"""### {i}. {message[:60]}{'...' if len(message) > 60 else ''}

- **Similaridade:** {score:.1f}%
- **Data/Hora:** {timestamp_entry}
- **Branch:** `{branch}`
- **Commit:** `{commit_hash}`
- **Arquivos alterados:** {files_changed}
- **Arquivo:** `{file_path}`

"""
            if preview:
                preview_clean = preview[:500].replace('`', "'")
                md += f"""**Nota/Contexto:**
> {preview_clean}{'...' if len(preview) > 500 else ''}

"""
            md += "---\n\n"

        md += f"""
## Dicas de Busca

- Use termos específicos para resultados mais precisos
- Experimente buscar por tipos de commit: "fix", "feat", "refactor"
- Busque por nomes de arquivos ou módulos
- Combine termos: "auth bug fix"

---

*Gerado por DiaryMCP - A Jornada do Desenvolvedor Consciente*
"""
        return md

    def _generate_analysis_markdown(self, session: dict) -> str:
        """Gerar documento Markdown com análise completa."""
        agents = session.get("agents", {})
        consensus = session.get("consensus", {})
        metadata = session.get("session", {}).get("metadata", {})

        timestamp = datetime.now().strftime("%d/%m/%Y às %H:%M")
        session_hash = metadata.get("session_hash", "N/A")[:8]

        md = f"""# 📜 Análise do Conselho dos 4 Agentes

**Data:** {timestamp}
**Sessão:** `{session_hash}`

---

## 🏛️ O Conselho se Reuniu

Quatro agentes de IA analisaram sua última sessão de desenvolvimento.
Cada um traz uma perspectiva única sobre seu trabalho.

---

## 🏗️ Arquiteto (Estrutura & Decisões)

{self._format_agent_markdown(agents.get("architect", {}), "architect")}

---

## 🔍 Code Reviewer (Qualidade & Boas Práticas)

{self._format_agent_markdown(agents.get("code_reviewer", {}), "code_reviewer")}

---

## 📖 Storyteller (Narrativa & Contexto)

{self._format_agent_markdown(agents.get("storyteller", {}), "storyteller")}

---

## 🔗 Connector (Padrões & Conexões)

{self._format_agent_markdown(agents.get("connector", {}), "connector")}

---

## ⚖️ Consenso Bizantino

{self._format_consensus_markdown(consensus)}

---

*Gerado por DiaryMCP - A Jornada do Desenvolvedor Consciente*
"""
        return md

    def _format_agent_markdown(self, agent_data: dict, agent_type: str) -> str:
        """Formatar dados de um agente em Markdown."""
        if not agent_data:
            return "*Aguardando análise...*"

        analysis = agent_data.get("analysis", {})
        confidence = agent_data.get("confidence", 0)

        md = f"**Confiança:** {confidence:.0%}\n\n"

        if agent_type == "storyteller":
            narrative = analysis.get("narrative", {})
            if isinstance(narrative, dict):
                if narrative.get("technical"):
                    md += f"### Resumo Técnico\n\n{narrative['technical']}\n\n"
                if narrative.get("personal"):
                    md += f"### Reflexão Pessoal\n\n{narrative['personal']}\n\n"
            elif narrative:
                md += f"{narrative}\n\n"

        elif agent_type == "architect":
            decisions = analysis.get("decisions", [])
            if decisions:
                md += "### Decisões Arquiteturais\n\n"
                for d in decisions[:5]:
                    if isinstance(d, dict):
                        md += f"- **{d.get('decision', d.get('title', 'Decisão'))}**\n"
                        if d.get('rationale'):
                            md += f"  - Motivo: {d['rationale']}\n"
                    else:
                        md += f"- {d}\n"
                md += "\n"

            tradeoffs = analysis.get("tradeoffs", [])
            if tradeoffs:
                md += "### Trade-offs Identificados\n\n"
                for t in tradeoffs[:5]:
                    if isinstance(t, dict):
                        md += f"- {t.get('tradeoff', t.get('description', str(t)))}\n"
                    else:
                        md += f"- {t}\n"
                md += "\n"

            risks = analysis.get("risks", [])
            if risks:
                md += "### ⚠️ Riscos\n\n"
                for r in risks[:5]:
                    if isinstance(r, dict):
                        md += f"- {r.get('risk', r.get('description', str(r)))}\n"
                    else:
                        md += f"- {r}\n"
                md += "\n"

        elif agent_type == "code_reviewer":
            facts = analysis.get("facts", [])
            if facts:
                md += "### Fatos Observados\n\n"
                for f in facts[:5]:
                    if isinstance(f, dict):
                        md += f"- {f.get('fact', f.get('description', str(f)))}\n"
                    else:
                        md += f"- {f}\n"
                md += "\n"

            insights = analysis.get("insights", [])
            if insights:
                md += "### Insights\n\n"
                for i in insights[:5]:
                    if isinstance(i, dict):
                        md += f"- {i.get('insight', i.get('description', str(i)))}\n"
                    else:
                        md += f"- {i}\n"
                md += "\n"

            findings = analysis.get("findings", [])
            if findings:
                md += "### Descobertas\n\n"
                for f in findings[:5]:
                    if isinstance(f, dict):
                        severity = f.get('severity', '')
                        icon = "🔴" if severity == "high" else "🟡" if severity == "medium" else "🟢"
                        md += f"- {icon} {f.get('finding', f.get('description', str(f)))}\n"
                    else:
                        md += f"- {f}\n"
                md += "\n"

        elif agent_type == "connector":
            patterns = analysis.get("patterns", [])
            if patterns:
                md += "### Padrões Identificados\n\n"
                for p in patterns[:5]:
                    if isinstance(p, dict):
                        md += f"- **{p.get('pattern', p.get('name', 'Padrão'))}**\n"
                        if p.get('description'):
                            md += f"  - {p['description']}\n"
                    else:
                        md += f"- {p}\n"
                md += "\n"

            insights = analysis.get("insights", [])
            if insights:
                md += "### Conexões Descobertas\n\n"
                for i in insights[:5]:
                    if isinstance(i, dict):
                        md += f"- {i.get('insight', i.get('description', str(i)))}\n"
                    else:
                        md += f"- {i}\n"
                md += "\n"

        # Recomendações (comum a todos)
        recommendations = analysis.get("recommendations", [])
        if recommendations:
            md += "### 💡 Recomendações\n\n"
            for r in recommendations[:5]:
                if isinstance(r, dict):
                    md += f"- {r.get('action', r.get('recommendation', r.get('description', str(r))))}\n"
                else:
                    md += f"- {r}\n"
            md += "\n"

        return md if md.strip() != f"**Confiança:** {confidence:.0%}" else "*Análise concluída sem detalhes adicionais.*"

    def _format_consensus_markdown(self, consensus: dict) -> str:
        """Formatar consenso em Markdown."""
        if not consensus:
            return "*Consenso ainda não alcançado.*"

        metadata = consensus.get("metadata", {})
        score = metadata.get("average_confidence", 0)
        total_agents = metadata.get("total_agents", 4)

        # Status baseado no score
        if score >= 0.9:
            status = "🏆 CONSENSO UNÂNIME"
        elif score >= 0.75:
            status = "✅ Forte Acordo"
        elif score >= 0.66:
            status = "🤝 Acordo Alcançado"
        else:
            status = "⚠️ Divergências Detectadas"

        md = f"**{status}** — Score: {score:.0%} ({total_agents} agentes)\n\n"

        # Narrativa
        narrative = consensus.get("narrative", {})
        if isinstance(narrative, dict):
            if narrative.get("technical"):
                md += f"### Resumo Técnico\n\n{narrative['technical']}\n\n"
            if narrative.get("personal"):
                md += f"### Reflexão\n\n{narrative['personal']}\n\n"

        # Fatos consolidados
        facts = consensus.get("facts", [])
        if facts:
            md += "### Fatos Consolidados\n\n"
            for f in facts[:10]:
                if isinstance(f, dict):
                    md += f"- {f.get('fact', f.get('description', str(f)))}\n"
                else:
                    md += f"- {f}\n"
            md += "\n"

        # Insights
        insights = consensus.get("insights", [])
        if insights:
            md += "### Insights do Conselho\n\n"
            for i in insights[:10]:
                if isinstance(i, dict):
                    md += f"- {i.get('insight', i.get('description', str(i)))}\n"
                else:
                    md += f"- {i}\n"
            md += "\n"

        # Riscos
        risks = consensus.get("risks", [])
        if risks:
            md += "### ⚠️ Riscos Identificados\n\n"
            for r in risks[:10]:
                if isinstance(r, dict):
                    md += f"- {r.get('risk', r.get('description', str(r)))}\n"
                else:
                    md += f"- {r}\n"
            md += "\n"

        # Recomendações
        recommendations = consensus.get("recommendations", [])
        if recommendations:
            md += "### 💡 Recomendações Finais\n\n"
            for r in recommendations[:10]:
                if isinstance(r, dict):
                    md += f"- {r.get('action', r.get('recommendation', str(r)))}\n"
                else:
                    md += f"- {r}\n"
            md += "\n"

        return md

    def _format_agents_response(self, session: dict) -> str:
        """Formatar resposta dos agentes de forma epica."""

        consensus = session.get("consensus", {})
        agent_results = session.get("agents", {})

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
            # Tentar diferentes campos dependendo do agente
            summary = None

            # Storyteller tem narrative.technical
            narrative = analysis.get("narrative", {})
            if isinstance(narrative, dict):
                summary = narrative.get("technical", narrative.get("personal", ""))
            elif isinstance(narrative, str):
                summary = narrative

            # Outros agentes podem ter insights ou recommendations
            if not summary:
                insights = analysis.get("insights", [])
                if insights and isinstance(insights, list) and len(insights) > 0:
                    first_insight = insights[0]
                    if isinstance(first_insight, dict):
                        summary = first_insight.get("description", first_insight.get("insight", ""))
                    else:
                        summary = str(first_insight)

            # Fallback para recommendations
            if not summary:
                recs = analysis.get("recommendations", [])
                if recs and isinstance(recs, list) and len(recs) > 0:
                    first_rec = recs[0]
                    if isinstance(first_rec, dict):
                        summary = first_rec.get("action", first_rec.get("recommendation", ""))
                    else:
                        summary = str(first_rec)

            if summary and isinstance(summary, str):
                return f"   {summary[:150]}..."

        return "   Analise concluida."

    def _format_consensus(self, consensus: dict) -> str:
        """Formatar consenso bizantino."""
        if not consensus:
            return " Consenso ainda nao alcancado."

        metadata = consensus.get("metadata", {})
        score = metadata.get("average_confidence", 0)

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
        self.client.track_command(user.id, "search")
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
            # Usar API Python diretamente (sem script bash para evitar códigos ANSI)
            import sys
            sys.path.insert(0, str(self.client.diary_path.parent))

            from local.search.searcher import EntrySearcher

            searcher = EntrySearcher(self.client.diary_path)
            results = searcher.search(query, top_k=10)

            if not results:
                await update.message.reply_text(f" Nenhum resultado para: _{query}_", parse_mode="Markdown")
                return

            # Award XP e registrar acao
            self.client.add_xp(user.id, 5, "semantic_search")
            self.client.record_daily_action(user.id, "search")

            # Resumo compacto para mensagem (1 linha por commit)
            summary_lines = []
            for i, entry in enumerate(results[:10], 1):
                score = entry['similarity_score'] * 100
                msg = entry.get('message', '')[:40] or 'N/A'
                date = entry['timestamp'][:10] if entry.get('timestamp') else '?'
                branch = entry.get('branch', '?')[:10]
                summary_lines.append(f"`{i}.` {date} | {msg}...")

            summary = "\n".join(summary_lines)

            # Info extra
            total_found = len(results)

            message = f"""
 **BUSCA: {total_found} resultados**

Query: _{query}_

{summary}

 Clique abaixo para ver detalhes completos
"""

            # Guardar resultados no contexto para o callback
            if not hasattr(context, 'user_data'):
                context.user_data = {}
            context.user_data['last_search_query'] = query
            context.user_data['last_search_results'] = results

            # Botão para baixar MD com detalhes
            keyboard = [[
                InlineKeyboardButton(" Ver Detalhes (MD)", callback_data=f"download_search:{user.id}")
            ]]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await update.message.reply_text(message, parse_mode="Markdown", reply_markup=reply_markup)

        except FileNotFoundError:
            await update.message.reply_text(
                " Índice de busca não encontrado.\n"
                "Execute: `/search --index` primeiro.",
                parse_mode="Markdown"
            )
        except ImportError as e:
            await update.message.reply_text(f" Módulo de busca não disponível: {str(e)[:100]}")
        except Exception as e:
            await update.message.reply_text(f" Erro na busca: {str(e)[:100]}")

    # -----------------------------------------------------------------------
    # DIARIO PESSOAL
    # -----------------------------------------------------------------------

    async def journal(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Menu do diario pessoal."""
        user = update.effective_user
        self.client.track_command(user.id, "journal")
        message = f"""
{'='*40}
   DIARIO PESSOAL
{'='*40}

Registre seu estado para correlacionar
com sua produtividade de codigo!

 /mood <estado> - Registrar humor
   Estados: happy, focused, tired,
   anxious, excited, stressed, neutral

 /energy <1-10> - Nivel de energia

 /challenge <texto> - Desafio do momento

 /win <texto> - Vitoria do dia!

 /timeline - Ver registros de hoje

{'='*40}
 "Conhece-te a ti mesmo" - Oraculo
{'='*40}
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    async def mood(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Registrar humor."""
        user = update.effective_user
        self.client.track_command(user.id, "mood")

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
        response = MOOD_RESPONSES.get(mood, "🎭 Humor registrado!")

        # XP
        xp_result = self.client.add_xp(user.id, 10, "mood_recorded")

        # Check for new badges
        new_badges = self.client.check_quest_badges(user.id)
        badge_msg = ""
        if new_badges:
            badge_msg = "\n\n🏆 **NOVA CONQUISTA!**\n"
            for badge in new_badges:
                badge_msg += f"{badge['emoji']} {badge['name']}: {badge['desc']}\n"

        message = f"""
{response}

🎭 Humor registrado: **{mood}**
✨ +{xp_result['xp_gained']} XP
{badge_msg}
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

        # Registrar energia separadamente
        self.client.record_energy(user.id, energy)
        self.client.track_command(user.id, "energy")

        # Mensagem baseada na energia
        if energy >= 9:
            msg = "⚡ ENERGIA MAXIMA! Voce esta imparavel!"
        elif energy >= 7:
            msg = "🔋 Boa energia! Otimo momento para coding!"
        elif energy >= 4:
            msg = "🔌 Energia estavel. Foco no essencial."
        else:
            msg = "🪫 Energia baixa. Considere uma pausa."

        xp_result = self.client.add_xp(user.id, 5, "energy_recorded")

        # Check for new badges
        new_badges = self.client.check_quest_badges(user.id)
        badge_msg = ""
        if new_badges:
            badge_msg = "\n\n🏆 **NOVA CONQUISTA!**\n"
            for badge in new_badges:
                badge_msg += f"{badge['emoji']} {badge['name']}: {badge['desc']}\n"

        message = f"""
{msg}

⚡ Energia registrada: **{energy}/10**
✨ +{xp_result['xp_gained']} XP
{badge_msg}"""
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

        # Registrar vitória com novo método
        self.client.record_win(user.id, win_text)
        self.client.track_command(user.id, "win")

        xp_result = self.client.add_xp(user.id, 25, "win_recorded")

        # Check for new badges
        new_badges = self.client.check_quest_badges(user.id)
        badge_msg = ""
        if new_badges:
            badge_msg = "\n🏆 **NOVA CONQUISTA!**\n"
            for badge in new_badges:
                badge_msg += f"{badge['emoji']} {badge['name']}: {badge['desc']}\n"

        # Mensagem epica
        celebrations = [
            "GLORIOSO!",
            "LENDARIO!",
            "EPICO!",
            "MAGNIFICO!",
            "ESPLENDIDO!"
        ]

        message = f"""
🏆🎉🏆

⚔️ **{random.choice(celebrations)}**

_{win_text}_

🎯 Voce e uma maquina de conquistas!
✨ +{xp_result['xp_gained']} XP
{badge_msg}
{'⭐'*15}
"""
        await update.message.reply_text(message, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # ESTATISTICAS
    # -----------------------------------------------------------------------

    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ver estatisticas do jogador."""
        user = update.effective_user
        self.client.track_command(user.id, "stats")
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
        self.client.track_command(user.id, "achievements")
        player = self.client.get_player_data(user.id)

        unlocked = player.get("achievements", [])

        # Separar conquistas com badges (Quest Badges) das normais
        quest_badges = []
        regular_achievements = []

        for ach_id, ach in ACHIEVEMENTS.items():
            if "badge" in ach:
                quest_badges.append((ach_id, ach))
            else:
                regular_achievements.append((ach_id, ach))

        message = f"""
{'='*40}
     🏆 GALERIA DE CONQUISTAS
{'='*40}

**QUEST BADGES** (com imagem especial)
"""
        # Quest badges - mostrar com botões para ver imagem
        keyboard = []
        for ach_id, ach in quest_badges:
            if ach_id in unlocked:
                message += f"✅ {ach['emoji']} **{ach['name']}**\n"
                message += f"   _{ach['desc']}_ (+{ach['xp']} XP)\n"
                # Adicionar botão para ver badge
                keyboard.append([InlineKeyboardButton(
                    f"🖼️ Ver Badge: {ach['name']}",
                    callback_data=f"badge_{ach_id}"
                )])
            else:
                message += f"🔒 **{ach['name']}**\n"
                message += f"   _{ach['desc']}_\n"

        message += f"""
**CONQUISTAS CLASSICAS**
"""
        for ach_id, ach in regular_achievements:
            if ach_id in unlocked:
                message += f"✅ {ach['emoji']} **{ach['name']}**\n"
                message += f"   _{ach['desc']}_ (+{ach['xp']} XP)\n"
            else:
                message += f"🔒 **???** - _???_\n"

        message += f"""
{'='*40}
🏅 {len(unlocked)}/{len(ACHIEVEMENTS)} Conquistas
{'='*40}
"""
        if keyboard:
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(message, parse_mode="Markdown", reply_markup=reply_markup)
        else:
            await update.message.reply_text(message, parse_mode="Markdown")

    async def badge_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Callback para mostrar imagem do badge."""
        query = update.callback_query
        await query.answer()

        # Extrair badge_id do callback_data
        badge_id = query.data.replace("badge_", "")

        if badge_id not in ACHIEVEMENTS:
            await query.message.reply_text("❌ Badge não encontrado.")
            return

        ach = ACHIEVEMENTS[badge_id]
        badge_file = ach.get("badge")

        if not badge_file:
            await query.message.reply_text("❌ Este badge não tem imagem.")
            return

        # Construir caminho do arquivo
        badge_path = self.client.diary_path.parent / "QuestBadges" / badge_file

        if not badge_path.exists():
            await query.message.reply_text(f"❌ Arquivo de badge não encontrado: {badge_file}")
            return

        # Enviar imagem
        caption = f"""
🏆 **{ach['name']}**

{ach['emoji']} _{ach['desc']}_

✨ +{ach['xp']} XP

_Parabéns por desbloquear este badge!_
"""
        with open(badge_path, "rb") as photo:
            await query.message.reply_photo(photo=photo, caption=caption, parse_mode="Markdown")

    # -----------------------------------------------------------------------
    # TIMELINE
    # -----------------------------------------------------------------------

    async def timeline(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ver timeline de hoje."""
        user = update.effective_user

        # Track command usage
        self.client.track_command(user.id, "timeline")
        self.client.track_timeline_use(user.id)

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
        self.client.track_command(user.id, "oracle")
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

    # -----------------------------------------------------------------------
    # PERGUNTAS AOS AGENTES COM MEMORIA (AGENTIC RAG)
    # -----------------------------------------------------------------------

    async def ask(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Perguntar aos agentes com raciocínio iterativo (Agentic RAG)."""
        user = update.effective_user
        self.client.track_command(user.id, "ask")
        query = " ".join(context.args) if context.args else ""

        if not query:
            await update.message.reply_text("""
**CONSULTE O AGENTE INTELIGENTE**

Uso: `/ask <sua pergunta>`

Exemplos:
`/ask quando foi a ultima vez que trabalhei no auth?`
`/ask qual foi meu maior desafio essa semana?`
`/ask resuma meu progresso no projeto`
`/ask que bugs apareceram recentemente?`

O agente navega seu historico para dar
respostas precisas e contextualizadas!

_Agora com memoria de conversa - suas perguntas
anteriores sao lembradas na mesma sessao!_
""", parse_mode="Markdown")
            return

        await update.message.reply_text(" Processando sua pergunta...", parse_mode="Markdown")

        try:
            import sys
            sys.path.insert(0, str(self.client.diary_path.parent))

            from cloud.agentic.controller import AgenticController
            from cloud.agentic.budget import AgentBudget

            # Usar session manager em cache
            session_mgr = self._get_session_manager()

            # Obter histórico de conversa
            conversation_history = session_mgr.get_conversation_history(user.id, limit=5)

            # Criar controller agentic
            controller = AgenticController(
                diary_path=self.client.diary_path,
                user_id=user.id,
                budget=AgentBudget(max_steps=5, max_time_seconds=25)
            )

            # Processar com loop agentic
            result = await controller.process(query, conversation_history)

            # Salvar na memória de conversa
            session_mgr.add_message(user.id, "user", query)
            session_mgr.add_message(user.id, "assistant", result.message, metadata={
                "confidence": result.confidence,
                "steps": result.steps_taken,
                "tools": result.tools_used
            })

            # Award XP e registrar
            self.client.add_xp(user.id, 10, "ask_agent")
            self.client.record_daily_action(user.id, "ask")

            # Formatar resposta
            confidence_emoji = "" if result.confidence >= 0.8 else "" if result.confidence >= 0.5 else ""

            # Info sobre o processamento
            steps_info = ""
            if result.steps_taken > 1:
                tools_str = ", ".join(result.tools_used) if result.tools_used else "busca inicial"
                steps_info = f"\n_{result.steps_taken} passos | {tools_str}_"

            message = f"""
{confidence_emoji} **Agente responde:**

{result.message}
{steps_info}

_Sessao ativa - suas perguntas anteriores sao lembradas!_
"""
            await update.message.reply_text(message, parse_mode="Markdown")

        except ImportError as e:
            # Fallback para RAG simples se agentic não disponível
            await self._ask_fallback(update, context, query)
        except Exception as e:
            await update.message.reply_text(f" Erro ao consultar agente: {str(e)[:150]}")

    async def _ask_fallback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, query: str):
        """Fallback para RAG simples se agentic falhar."""
        try:
            import sys
            sys.path.insert(0, str(self.client.diary_path.parent))

            from cloud.memory.retriever import MemoryRetriever
            from cloud.memory.context_builder import ContextBuilder
            from cloud.memory.router import AgentRouter

            user = update.effective_user

            retriever = MemoryRetriever(self.client.diary_path)
            memory = retriever.search(query, user_id=user.id, limit=5)

            router = AgentRouter()
            agent_type = router.select_agent(query)
            agent_info = ContextBuilder().get_agent_info(agent_type)

            builder = ContextBuilder()
            enriched_prompt = builder.build_prompt(query, memory, agent_type)

            response_text = await self._call_llm_with_context(enriched_prompt)

            self.client.add_xp(user.id, 10, "ask_agent")
            self.client.record_daily_action(user.id, "ask")

            emoji = agent_info.get("emoji", "")
            name = agent_info.get("name", agent_type.title())

            context_info = ""
            if memory.sessions:
                context_info = f"\n_Baseado em {len(memory.sessions)} sessoes relevantes_"

            message = f"""
{emoji} **{name}** responde:

{response_text}
{context_info}

_(modo simples)_
"""
            await update.message.reply_text(message, parse_mode="Markdown")

        except Exception as e:
            await update.message.reply_text(f" Erro no fallback: {str(e)[:100]}")

    async def _call_llm_with_context(self, prompt: str) -> str:
        """Chamar LLM com o prompt enriquecido."""
        try:
            import sys
            import yaml
            import os
            sys.path.insert(0, str(self.client.diary_path.parent))

            from cloud.llm.client import LLMClient, LLMConfig

            # Carregar config do credentials.yaml
            api_key = None
            model = "gpt-4o-mini"

            creds_path = self.client.diary_path / "config" / "credentials.yaml"
            if creds_path.exists():
                with open(creds_path) as f:
                    creds = yaml.safe_load(f)
                    llm_config = creds.get("llm", {})
                    api_key = llm_config.get("openai_api_key")
                    if llm_config.get("model"):
                        model = llm_config.get("model")

            # Fallback para variável de ambiente
            if not api_key:
                api_key = os.environ.get("OPENAI_API_KEY")

            # Criar cliente LLM
            config = LLMConfig(
                model=model,
                max_tokens=1000,
                temperature=0.7,
                api_key=api_key
            )
            client = LLMClient(config)

            # System prompt para resposta conversacional
            system_prompt = """Voce e um agente de IA que ajuda desenvolvedores a entender seu historico de projeto.
Voce tem acesso ao contexto historico fornecido e deve dar respostas uteis e personalizadas.
Responda de forma concisa mas completa, em portugues.
Use Markdown para formatacao quando apropriado."""

            response = client.call(system_prompt, prompt)
            return response.content

        except Exception as e:
            # Fallback: resposta baseada apenas no contexto local
            return f"Desculpe, nao consegui processar sua pergunta no momento. Erro: {str(e)[:100]}"
