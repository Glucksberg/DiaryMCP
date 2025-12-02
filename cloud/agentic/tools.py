"""
Definição das ferramentas (tools) disponíveis para o agente.

Cada tool é uma função que o agente pode chamar durante seu loop de raciocínio.
O LLM não executa as tools - ele apenas declara a intenção, e o ToolExecutor executa.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from shared.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ToolDefinition:
    """Definição de uma tool para o agente."""

    name: str
    description: str
    parameters: Dict[str, Any]  # JSON Schema dos parâmetros
    handler: Callable[..., Any]  # Função que executa a tool
    cost: float = 1.0  # Custo em "unidades" para budget


@dataclass
class ToolResult:
    """Resultado da execução de uma tool."""

    tool_name: str
    success: bool
    data: Any
    error: Optional[str] = None
    tokens_estimate: int = 0  # Estimativa de tokens consumidos


class ToolRegistry:
    """Registro central de tools disponíveis para o agente."""

    def __init__(self, diary_path: str | Path):
        self.diary_path = Path(diary_path)
        self._tools: Dict[str, ToolDefinition] = {}
        self._searcher = None  # Cache do EntrySearcher

        # Adicionar path do projeto ao sys.path uma única vez
        import sys
        project_path = str(self.diary_path.parent)
        if project_path not in sys.path:
            sys.path.insert(0, project_path)

        self._register_default_tools()

    def _get_searcher(self):
        """Obtém instância do EntrySearcher (lazy loading com cache)."""
        if self._searcher is None:
            from local.search.searcher import EntrySearcher
            self._searcher = EntrySearcher(self.diary_path)
        return self._searcher

    def _register_default_tools(self):
        """Registra as tools padrão do sistema."""

        # Tool: Busca semântica
        self.register(ToolDefinition(
            name="search_semantic",
            description="Busca semântica no histórico de commits e entradas. "
                       "Use para encontrar informações sobre trabalhos anteriores.",
            parameters={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Texto para buscar (ex: 'bug de autenticação', 'refatoração do módulo X')"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Número máximo de resultados (1-10)",
                        "default": 5
                    }
                },
                "required": ["query"]
            },
            handler=self._search_semantic,
            cost=1.0
        ))

        # Tool: Detalhes de uma entrada
        self.register(ToolDefinition(
            name="get_entry_detail",
            description="Obtém detalhes completos de uma entrada específica. "
                       "Use quando precisar de mais contexto sobre um resultado da busca.",
            parameters={
                "type": "object",
                "properties": {
                    "entry_id": {
                        "type": "string",
                        "description": "ID da entrada (ex: '2025-11-28T15-30-00')"
                    }
                },
                "required": ["entry_id"]
            },
            handler=self._get_entry_detail,
            cost=0.5
        ))

        # Tool: Listar entradas recentes
        self.register(ToolDefinition(
            name="list_recent",
            description="Lista as entradas mais recentes. "
                       "Use para ver atividade recente sem busca específica.",
            parameters={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Número de entradas (1-20)",
                        "default": 10
                    }
                },
                "required": []
            },
            handler=self._list_recent,
            cost=0.5
        ))

        # Tool: Filtrar por branch
        self.register(ToolDefinition(
            name="filter_by_branch",
            description="Filtra entradas por branch específica. "
                       "Use quando o usuário perguntar sobre uma branch específica.",
            parameters={
                "type": "object",
                "properties": {
                    "branch": {
                        "type": "string",
                        "description": "Nome da branch (ex: 'main', 'feature/auth')"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Número máximo de resultados",
                        "default": 10
                    }
                },
                "required": ["branch"]
            },
            handler=self._filter_by_branch,
            cost=1.0
        ))

        # Tool: Dados do jogador
        self.register(ToolDefinition(
            name="get_player_stats",
            description="Obtém estatísticas e estado do jogador (XP, nível, mood, conquistas). "
                       "Use para personalizar respostas com contexto do desenvolvedor.",
            parameters={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "ID do usuário Telegram"
                    }
                },
                "required": ["user_id"]
            },
            handler=self._get_player_stats,
            cost=0.3
        ))

        # Tool: Responder (finaliza o loop)
        self.register(ToolDefinition(
            name="respond",
            description="Responde ao usuário. Use quando tiver informação suficiente. "
                       "SEMPRE use esta tool para finalizar - nunca responda sem ela.",
            parameters={
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "Resposta para o usuário em Markdown"
                    },
                    "confidence": {
                        "type": "number",
                        "description": "Confiança na resposta (0.0 a 1.0)",
                        "default": 0.8
                    }
                },
                "required": ["message"]
            },
            handler=self._respond,
            cost=0.0
        ))

    def register(self, tool: ToolDefinition):
        """Registra uma nova tool."""
        self._tools[tool.name] = tool
        logger.debug("Tool registrada: %s", tool.name)

    def get(self, name: str) -> Optional[ToolDefinition]:
        """Obtém uma tool pelo nome."""
        return self._tools.get(name)

    def list_tools(self) -> List[ToolDefinition]:
        """Lista todas as tools registradas."""
        return list(self._tools.values())

    def get_openai_tools_schema(self) -> List[Dict[str, Any]]:
        """Retorna schema das tools no formato OpenAI Function Calling."""
        tools = []
        for tool in self._tools.values():
            # Não incluir "respond" no schema - é tratado especialmente
            if tool.name == "respond":
                continue
            tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters
                }
            })
        return tools

    def execute(self, tool_name: str, **kwargs) -> ToolResult:
        """Executa uma tool com os parâmetros fornecidos."""
        tool = self.get(tool_name)
        if not tool:
            return ToolResult(
                tool_name=tool_name,
                success=False,
                data=None,
                error=f"Tool '{tool_name}' não encontrada"
            )

        try:
            logger.info("Executando tool: %s(%s)", tool_name, kwargs)
            result = tool.handler(**kwargs)

            # Estimar tokens do resultado
            tokens = self._estimate_tokens(result)

            return ToolResult(
                tool_name=tool_name,
                success=True,
                data=result,
                tokens_estimate=tokens
            )
        except Exception as e:
            logger.error("Erro ao executar tool %s: %s", tool_name, e)
            return ToolResult(
                tool_name=tool_name,
                success=False,
                data=None,
                error=str(e)
            )

    def _estimate_tokens(self, data: Any) -> int:
        """Estima tokens de um resultado."""
        if data is None:
            return 0
        text = json.dumps(data, default=str) if not isinstance(data, str) else data
        # Estimativa: ~4 caracteres por token
        return len(text) // 4

    # -------------------------------------------------------------------------
    # Implementações das Tools
    # -------------------------------------------------------------------------

    def _search_semantic(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Busca semântica usando FAISS."""
        try:
            searcher = self._get_searcher()
            results = searcher.search(query, top_k=min(limit, 10))

            # Formatar resultados de forma compacta
            formatted = []
            for r in results:
                formatted.append({
                    "entry_id": r.get("entry_id", ""),
                    "timestamp": r.get("timestamp", "")[:19],  # Sem timezone
                    "message": r.get("message", "")[:100],
                    "branch": r.get("branch", ""),
                    "similarity": round(r.get("similarity_score", 0) * 100, 1),
                    "files_changed": r.get("files_changed", 0),
                    "preview": r.get("preview", "")[:200]
                })

            return formatted
        except FileNotFoundError:
            return [{"error": "Índice de busca não encontrado. Execute indexação primeiro."}]
        except Exception as e:
            return [{"error": str(e)}]

    def _get_entry_detail(self, entry_id: str) -> Dict[str, Any]:
        """Obtém detalhes completos de uma entrada."""
        try:
            # Procurar arquivo da entrada
            entries_dir = self.diary_path / "data" / "entries"

            # Tentar encontrar pelo ID (que pode ser parte do nome do arquivo)
            matching_files = list(entries_dir.glob(f"*{entry_id}*.json"))

            if not matching_files:
                # Tentar formato direto
                entry_file = entries_dir / f"{entry_id}.json"
                if entry_file.exists():
                    matching_files = [entry_file]

            if not matching_files:
                return {"error": f"Entrada '{entry_id}' não encontrada"}

            # Carregar primeira correspondência
            with open(matching_files[0], encoding='utf-8') as f:
                entry = json.load(f)

            # Extrair informações relevantes
            return {
                "timestamp": entry.get("timestamp", ""),
                "message": entry.get("message", entry.get("note", "")),
                "branch": entry.get("git", {}).get("branch", entry.get("branch", "")),
                "commit_hash": entry.get("git", {}).get("commit_hash", "")[:8],
                "files_changed": entry.get("git", {}).get("files_changed", []),
                "diff_summary": entry.get("git", {}).get("diff_summary", "")[:500],
                "note": entry.get("note", ""),
                "cloud_analysis": entry.get("cloud_analysis", {}).get("narrative", {})
            }
        except Exception as e:
            return {"error": str(e)}

    def _list_recent(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Lista entradas recentes."""
        try:
            searcher = self._get_searcher()
            results = searcher.get_recent_entries(limit=min(limit, 20))

            formatted = []
            for r in results:
                formatted.append({
                    "entry_id": r.get("entry_id", ""),
                    "timestamp": r.get("timestamp", "")[:19],
                    "message": r.get("message", "")[:80],
                    "branch": r.get("branch", ""),
                    "files_changed": r.get("files_changed", 0)
                })

            return formatted
        except Exception as e:
            return [{"error": str(e)}]

    def _filter_by_branch(self, branch: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Filtra entradas por branch."""
        try:
            searcher = self._get_searcher()
            # Buscar todas e filtrar (não ideal, mas funciona)
            results = searcher.search(branch, top_k=50, filters={"branch": branch})

            formatted = []
            for r in results[:limit]:
                formatted.append({
                    "entry_id": r.get("entry_id", ""),
                    "timestamp": r.get("timestamp", "")[:19],
                    "message": r.get("message", "")[:80],
                    "branch": r.get("branch", ""),
                    "files_changed": r.get("files_changed", 0)
                })

            return formatted
        except Exception as e:
            return [{"error": str(e)}]

    def _get_player_stats(self, user_id: int) -> Dict[str, Any]:
        """Obtém estatísticas do jogador."""
        try:
            player_file = self.diary_path / "players" / f"{user_id}.json"

            if not player_file.exists():
                return {"error": "Jogador não encontrado", "user_id": user_id}

            with open(player_file, encoding='utf-8') as f:
                player = json.load(f)

            # Extrair dados relevantes
            return {
                "user_id": user_id,
                "level": player.get("level", 1),
                "xp": player.get("xp", 0),
                "class": player.get("class", "NOVATO"),
                "achievements_count": len(player.get("achievements", [])),
                "last_mood": player.get("mood_history", [{}])[-1] if player.get("mood_history") else None,
                "recent_wins": player.get("wins", [])[-3:],
                "recent_challenges": player.get("challenges", [])[-3:]
            }
        except Exception as e:
            return {"error": str(e)}

    def _respond(self, message: str, confidence: float = 0.8) -> Dict[str, Any]:
        """Finaliza o loop com uma resposta."""
        return {
            "type": "final_response",
            "message": message,
            "confidence": confidence
        }
