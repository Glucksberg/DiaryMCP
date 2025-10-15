class CloudUploader:
    """Stub do uploader para a cloud (v2)."""
    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url

    def upload(self, payload: dict) -> dict:
        # Implementar chamada real ao orquestrador
        return {"success": True, "entry_id": "stub-0001"}
