from __future__ import annotations

from typing import Dict, List, Optional


try:  # pragma: no cover - optional dependency
    import pinecone
except ImportError:  # pragma: no cover - optional dependency
    pinecone = None

try:  # pragma: no cover - optional dependency
    from sentence_transformers import SentenceTransformer
except ImportError:  # pragma: no cover - optional dependency
    SentenceTransformer = None


class PineconeMemory:
    """Abstraction over Pinecone vector store with graceful fallback."""

    def __init__(self, api_key: str | None = None, environment: str | None = None, index_name: str = "diarymcp") -> None:
        self.index_name = index_name
        self._backend = "local"
        self._local_entries: List[Dict] = []

        if pinecone and SentenceTransformer and api_key and environment:
            pinecone.init(api_key=api_key, environment=environment)
            if index_name not in pinecone.list_indexes():
                pinecone.create_index(name=index_name, dimension=768, metric="cosine")
            self.index = pinecone.Index(index_name)
            self.encoder = SentenceTransformer("all-mpnet-base-v2")
            self._backend = "pinecone"
        else:
            self.index = None
            self.encoder = None

    def store_entry(self, entry: Dict, namespace: str = "default") -> int:
        if self._backend == "pinecone":
            texts, metadata_list = self._prepare_texts(entry)
            if not texts:
                return 0
            embeddings = self.encoder.encode(texts)
            vectors = []
            for idx, (text, embedding, metadata) in enumerate(zip(texts, embeddings, metadata_list)):
                vectors.append((f"{entry['session_hash']}_{idx}", embedding.tolist(), metadata))
            self.index.upsert(vectors, namespace=namespace)
            return len(vectors)

        self._local_entries.append({"entry": entry, "namespace": namespace})
        return 1

    def search(self, query: str, namespace: str = "default", filter_dict: Optional[Dict] = None, top_k: int = 10) -> List[Dict]:
        if self._backend == "pinecone":
            embedding = self.encoder.encode([query])[0]
            results = self.index.query(
                vector=embedding.tolist(),
                filter=filter_dict,
                top_k=top_k,
                include_metadata=True,
                namespace=namespace,
            )
            return [
                {
                    "score": match.score,
                    "session_hash": match.metadata.get("session_hash"),
                    "type": match.metadata.get("type"),
                    "text": match.metadata.get("text"),
                    "timestamp": match.metadata.get("timestamp"),
                    "project": match.metadata.get("project"),
                }
                for match in results.matches
            ]

        matches = []
        for item in self._local_entries:
            if item["namespace"] != namespace:
                continue
            text = self._entry_text(item["entry"])
            if query.lower() in text.lower():
                matches.append(
                    {
                        "score": 1.0,
                        "session_hash": item["entry"].get("session_hash"),
                        "type": "text",
                        "text": text[:200],
                        "timestamp": item["entry"].get("timestamp"),
                        "project": item["entry"].get("project"),
                    }
                )
        return matches[:top_k]

    def find_similar_sessions(self, session_hash: str, namespace: str = "default", top_k: int = 5) -> List[Dict]:
        if self._backend == "pinecone":
            ids = [f"{session_hash}_{idx}" for idx in range(10)]
            fetched = self.index.fetch(ids=ids, namespace=namespace)
            if not fetched.vectors:
                return []
            mean_embedding = [
                sum(values) / len(values)
                for values in zip(*(vec.values for vec in fetched.vectors.values()))
            ]
            results = self.index.query(
                vector=mean_embedding,
                filter={"session_hash": {"$ne": session_hash}},
                top_k=top_k,
                include_metadata=True,
                namespace=namespace,
            )
            seen = {}
            for match in results.matches:
                key = match.metadata.get("session_hash")
                if key not in seen:
                    seen[key] = {
                        "session_hash": key,
                        "score": match.score,
                        "timestamp": match.metadata.get("timestamp"),
                        "project": match.metadata.get("project"),
                    }
            return list(seen.values())[:top_k]

        base_entry = next((item for item in self._local_entries if item["entry"].get("session_hash") == session_hash), None)
        if not base_entry:
            return []
        base_text = self._entry_text(base_entry["entry"])
        matches = []
        for item in self._local_entries:
            if item is base_entry:
                continue
            text = self._entry_text(item["entry"])
            overlap = self._text_overlap(base_text, text)
            if overlap > 0:
                matches.append(
                    {
                        "session_hash": item["entry"].get("session_hash"),
                        "score": overlap,
                        "timestamp": item["entry"].get("timestamp"),
                        "project": item["entry"].get("project"),
                    }
                )
        matches.sort(key=lambda item: item["score"], reverse=True)
        return matches[:top_k]

    # Helpers ------------------------------------------------------------

    def _prepare_texts(self, entry: Dict) -> tuple[List[str], List[Dict]]:
        texts = [
            entry.get("narrative", {}).get("technical"),
            entry.get("narrative", {}).get("personal"),
        ]
        texts = [text for text in texts if text]
        metadata_list = []
        for idx, text in enumerate(texts):
            metadata_list.append(
                {
                    "session_hash": entry.get("session_hash"),
                    "type": ["technical", "personal"][idx],
                    "text": text[:1000],
                    "timestamp": entry.get("timestamp"),
                    "project": entry.get("project"),
                }
            )
        return texts, metadata_list

    def _entry_text(self, entry: Dict) -> str:
        narrative = entry.get("narrative", {})
        return " ".join(filter(None, [narrative.get("technical"), narrative.get("personal")]))

    def _text_overlap(self, a: str, b: str) -> float:
        if not a or not b:
            return 0.0
        set_a = set(a.lower().split())
        set_b = set(b.lower().split())
        union = len(set_a | set_b) or 1
        return len(set_a & set_b) / union
