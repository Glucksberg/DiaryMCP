class ContextCollector:
    """Stub do coletor de contexto (v2)."""
    def __init__(self, project_root: str = "."):
        self.project_root = project_root

    def collect_full_context(self) -> dict:
        return {"status": "ok", "project_root": self.project_root}
