import threading
from typing import List
from typing import Optional

from sentence_transformers import CrossEncoder

from app.services.retrieval.retrieval_result import RetrievalResult


class RerankerService:
    def __init__(
        self,
        model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
    ):
        self.model: Optional[CrossEncoder] = None
        self.model_name = model_name
        self._model_lock = threading.Lock()

    def _get_model(self) -> CrossEncoder:
        if self.model is None:
            with self._model_lock:
                if self.model is None:
                    self.model = CrossEncoder(self.model_name)

        return self.model

    def rerank(
        self,
        query: str,
        results: List[RetrievalResult],
        top_k: int = 5,
    ) -> List[RetrievalResult]:
        if not results:
            return []

        pairs = [
            (query, result.chunk.content)
            for result in results
        ]

        scores = self._get_model().predict(pairs)

        for result, score in zip(results, scores):
            result.reranker_score = float(score)

        results.sort(
            key=lambda result: result.reranker_score,
            reverse=True,
        )

        return results[:top_k]


reranker_service = RerankerService()
