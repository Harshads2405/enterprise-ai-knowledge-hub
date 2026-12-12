import threading
from typing import Optional

from sentence_transformers import SentenceTransformer


class EmbeddingService:
    def __init__(self):
        self.model: Optional[SentenceTransformer] = None
        self._model_lock = threading.Lock()

    def _get_model(self) -> SentenceTransformer:
        if self.model is None:
            with self._model_lock:
                if self.model is None:
                    self.model = SentenceTransformer(
                        "Orange/orange-nomic-v1.5-1536",
                        trust_remote_code=True,
                    )

        return self.model

    def embed_document(self, text: str) -> list:
        embedding = self._get_model().encode(
            f"search_document: {text}",
            normalize_embeddings=True,
        )

        return embedding.tolist()

    def embed_query(self, text: str) -> list:
        embedding = self._get_model().encode(
            f"search_query: {text}",
            normalize_embeddings=True,
        )

        return embedding.tolist()


embedding_service = EmbeddingService()
