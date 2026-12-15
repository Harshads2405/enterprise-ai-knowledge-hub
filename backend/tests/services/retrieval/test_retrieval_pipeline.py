
from types import SimpleNamespace

from app.services.retrieval.retrieval_pipeline import RetrievalPipeline


def make_result(chunk_id: int, score: float):
    return SimpleNamespace(
        chunk=SimpleNamespace(id=chunk_id),
        reranker_score=score,
        best_reranker_score=score,
        retrieval_queries=[],
        retrieval_ranks=[],
        retrieval_count=1,
        best_retrieval_rank=1,
        reranker_scores=[score],
        reranker_queries=[],
        best_reranker_query=None,
    )


def test_candidate_limit_defaults_from_final_limit(monkeypatch):
    pipeline = RetrievalPipeline()
    captured = {}

    def fake_embed_query(query):
        return [0.1]

    def fake_hybrid_search(**kwargs):
        captured["limit"] = kwargs["limit"]
        captured["organization_id"] = kwargs["organization_id"]
        return [make_result(i, 1.0 - i * 0.1) for i in range(1, 11)]

    def fake_rerank(query, results, top_k):
        captured["rerank_top_k"] = top_k
        return results[:top_k]

    monkeypatch.setattr(
        "app.services.retrieval.retrieval_pipeline.embedding_service.embed_query",
        fake_embed_query,
    )
    monkeypatch.setattr(
        "app.services.retrieval.retrieval_pipeline.vector_search.hybrid_search",
        fake_hybrid_search,
    )
    monkeypatch.setattr(
        "app.services.retrieval.retrieval_pipeline.reranker_service.rerank",
        fake_rerank,
    )

    results = pipeline.retrieve(
        search_queries=["test query"],
        organization_id=1,
        limit=5,
    )

    assert captured["organization_id"] == 1
    assert captured["limit"] == 10
    assert captured["rerank_top_k"] == 10
    assert len(results) == 5


def test_explicit_candidate_limit_is_independent_of_final_limit(monkeypatch):
    pipeline = RetrievalPipeline()
    captured = {}

    def fake_embed_query(query):
        return [0.1]

    def fake_hybrid_search(**kwargs):
        captured["limit"] = kwargs["limit"]
        captured["organization_id"] = kwargs["organization_id"]
        return [make_result(i, 1.0 - i * 0.1) for i in range(1, 6)]

    def fake_rerank(query, results, top_k):
        captured["rerank_top_k"] = top_k
        return results[:top_k]

    monkeypatch.setattr(
        "app.services.retrieval.retrieval_pipeline.embedding_service.embed_query",
        fake_embed_query,
    )
    monkeypatch.setattr(
        "app.services.retrieval.retrieval_pipeline.vector_search.hybrid_search",
        fake_hybrid_search,
    )
    monkeypatch.setattr(
        "app.services.retrieval.retrieval_pipeline.reranker_service.rerank",
        fake_rerank,
    )

    results = pipeline.retrieve(
        search_queries=["test query"],
        organization_id=1,
        candidate_limit=5,
        limit=3,
    )

    assert captured["organization_id"] == 1
    assert captured["limit"] == 5
    assert captured["rerank_top_k"] == 5
    assert len(results) == 3


def test_filters_low_score_and_duplicate_evidence(monkeypatch):
    pipeline = RetrievalPipeline()

    def make_evidence(chunk_id, score, content, source_name):
        return SimpleNamespace(
            chunk=SimpleNamespace(
                id=chunk_id,
                chunk_index=0,
                content=content,
                document=SimpleNamespace(source_name=source_name),
            ),
            reranker_score=score,
            best_reranker_score=score,
            retrieval_queries=[],
            retrieval_ranks=[],
            retrieval_count=1,
            best_retrieval_rank=1,
            reranker_scores=[score],
            reranker_queries=[],
            best_reranker_query=None,
        )

    monkeypatch.setattr(
        "app.services.retrieval.retrieval_pipeline.embedding_service.embed_query",
        lambda query: [0.1],
    )
    monkeypatch.setattr(
        "app.services.retrieval.retrieval_pipeline.vector_search.hybrid_search",
        lambda **kwargs: [
            make_evidence(1, 8.0, "Same policy text", "policy.txt"),
            make_evidence(2, 7.0, "Same policy text", "duplicate.txt"),
            make_evidence(3, -2.0, "Unrelated text", "other.txt"),
        ],
    )
    monkeypatch.setattr(
        "app.services.retrieval.retrieval_pipeline.reranker_service.rerank",
        lambda query, results, top_k: results,
    )

    results = pipeline.retrieve(
        search_queries=["policy question"],
        organization_id=1,
        limit=5,
    )

    assert [result.chunk.id for result in results] == [1]
