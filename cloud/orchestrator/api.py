try:
    from fastapi import FastAPI
except Exception:
    # Fallback simples caso fastapi não esteja no ambiente
    class FastAPI:
        def __init__(self, *_, **__):
            pass

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok", "service": "orchestrator", "version": "v2-stub"}
