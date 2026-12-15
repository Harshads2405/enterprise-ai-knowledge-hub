
from unittest.mock import patch
import importlib

import pytest

from app.services.rag.rag_service import rag_service
from app.services.llm.llm_metrics import LLMRequestMetrics
from app.services.query_rewriting.query_rewriter_service import (
    query_rewriter_service,
)
from app.services.multi_query.multi_query_service import multi_query_service
from app.services.context_compression.context_compressor import (
    context_compressor,
)
from app.services.ambiguity.ambiguity_detector import ambiguity_detector
from app.services.ambiguity.ambiguity_analysis_service import (
    ambiguity_analysis_service,
)
from app.services.retrieval.retrieval_result import RetrievalResult


@pytest.fixture(autouse=True)
def deterministic_search_queries(monkeypatch):
    monkeypatch.setattr(
        query_rewriter_service,
        "rewrite",
        lambda query: query.strip(),
    )
    monkeypatch.setattr(
        multi_query_service,
        "generate",
        lambda query, num_queries=3: [query],
    )


def test_invalid_llm_citation_triggers_safe_fallback(monkeypatch):
    from types import SimpleNamespace

    source_content = (
        "The IT security team investigates reported security incidents."
    )
    results = [
        RetrievalResult(
            chunk=SimpleNamespace(
                id=index,
                document_id=42,
                chunk_index=index,
                content=source_content,
                chunk_metadata={},
                document=SimpleNamespace(
                    source_name="it-incident-response-policy.txt",
                ),
            ),
            retrieval_score=0.9,
        )
        for index in range(1, 4)
    ]

    monkeypatch.setattr(rag_service, "retrieve", lambda **kwargs: results)
    monkeypatch.setattr(
        context_compressor,
        "compress",
        lambda **kwargs: results,
    )
    monkeypatch.setattr(
        ambiguity_detector,
        "has_explicit_topic",
        lambda query: True,
    )
    monkeypatch.setattr(
        ambiguity_analysis_service,
        "analyze",
        lambda **kwargs: SimpleNamespace(is_ambiguous=False),
    )

    def fake_chat_with_metrics(prompt: str, model=None):
        return (
            "The IT security team investigates reported security incidents. "
            "[Source 99]",
            LLMRequestMetrics(
                model="openai/gpt-oss-20b",
                latency_ms=10.0,
                success=True,
            ),
        )

    with patch(
        "app.services.langchain.llm.groq_client.chat_with_metrics",
        side_effect=fake_chat_with_metrics,
    ):
        result = rag_service.generate(
            "Who investigates reported security incidents?",
            organization_id=9,
            limit=3,
        )

    assert result.answer == (
        "I couldn't safely verify the source citations for this answer. "
        "Please try the question again."
    )

    assert result.should_clarify is False
    assert len(result.sources) == 0

def test_policy_modality_violation_triggers_safe_fallback(monkeypatch):
    from types import SimpleNamespace

    source_content = (
        "Employees should obtain manager approval before working remotely."
    )
    results = [
        RetrievalResult(
            chunk=SimpleNamespace(
                id=index,
                document_id=42,
                chunk_index=index,
                content=source_content,
                chunk_metadata={},
                document=SimpleNamespace(
                    source_name="remote-work-policy.pdf",
                ),
            ),
            retrieval_score=0.9,
        )
        for index in range(1, 4)
    ]

    monkeypatch.setattr(
        rag_service,
        "retrieve",
        lambda **kwargs: results,
    )
    monkeypatch.setattr(
        context_compressor,
        "compress",
        lambda **kwargs: results,
    )
    monkeypatch.setattr(
        ambiguity_detector,
        "has_explicit_topic",
        lambda query: True,
    )
    monkeypatch.setattr(
        ambiguity_analysis_service,
        "analyze",
        lambda **kwargs: SimpleNamespace(is_ambiguous=False),
    )

    def fake_chat_with_metrics(prompt: str, model=None):
        return (
            "Remote work requires manager approval before an employee "
            "works remotely. [Source 1]",
            LLMRequestMetrics(
                model="openai/gpt-oss-20b",
                latency_ms=10.0,
                success=True,
            ),
        )

    with patch(
        "app.services.langchain.llm.groq_client.chat_with_metrics",
        side_effect=fake_chat_with_metrics,
    ):
        result = rag_service.generate(
            "What approval is required for remote work?",
            organization_id=9,
            limit=3,
        )

    assert result.answer == (
        "I couldn't safely verify the policy requirements "
        "in this answer. Please try the question again."
    )

    assert result.should_clarify is False
    assert len(result.sources) == 1

def test_rejects_citation_to_chunk_removed_by_compression(monkeypatch):
    from types import SimpleNamespace

    rag_module = importlib.import_module(
    "app.services.rag.rag_service"
    )

    def make_result(chunk_id, content):
        chunk = SimpleNamespace(
            id=chunk_id,
            document_id=42,
            chunk_index=chunk_id,
            chunk_metadata={},
            content=content,
            document=SimpleNamespace(
                source_name="policy.pdf",
            ),
        )

        return SimpleNamespace(
            chunk=chunk,
            retrieval_score=0.9,
            reranker_score=None,
            compressed_content=content,
        )

    first = make_result(
        1,
        "Employees must submit travel receipts.",
    )
    second = make_result(
        2,
        "Employees must obtain manager approval.",
    )

    monkeypatch.setattr(
        rag_module.rag_service,
        "retrieve",
        lambda **kwargs: [first, second],
    )

    monkeypatch.setattr(
        rag_module.context_compressor,
        "compress",
        lambda **kwargs: [second],
    )

    monkeypatch.setattr(
        rag_module.ambiguity_detector,
        "has_explicit_topic",
        lambda query: True,
    )

    monkeypatch.setattr(
        rag_module.ambiguity_analysis_service,
        "analyze",
        lambda **kwargs: SimpleNamespace(
            is_ambiguous=False,
        ),
    )

    monkeypatch.setattr(
        rag_module.langchain_generation_service,
        "generate_from_prompt",
        lambda **kwargs: (
            "Employees must obtain manager approval. [Source 2]"
        ),
    )

    result = rag_module.rag_service.generate(
        "What approval is required?",
        organization_id=9,
        limit=2,
    )

    assert result.answer == (
        "I couldn't safely verify the source citations for this answer. "
        "Please try the question again."
    )

def test_accepts_citation_to_retained_chunk_after_compression(monkeypatch):
    from types import SimpleNamespace

    import importlib

    rag_module = importlib.import_module(
        "app.services.rag.rag_service"
    )

    def make_result(chunk_id, content):
        chunk = SimpleNamespace(
            id=chunk_id,
            document_id=42,
            chunk_index=chunk_id,
            chunk_metadata={},
            content=content,
            document=SimpleNamespace(source_name="policy.pdf"),
        )

        return SimpleNamespace(
            chunk=chunk,
            retrieval_score=0.9,
            reranker_score=None,
            compressed_content=content,
        )

    removed = make_result(
        1,
        "Employees should consider submitting travel receipts.",
    )
    retained = make_result(
        2,
        "Employees must obtain manager approval.",
    )

    monkeypatch.setattr(
        rag_module.rag_service,
        "retrieve",
        lambda **kwargs: [removed, retained],
    )
    monkeypatch.setattr(
        rag_module.context_compressor,
        "compress",
        lambda **kwargs: [retained],
    )
    monkeypatch.setattr(
        rag_module.ambiguity_detector,
        "has_explicit_topic",
        lambda query: True,
    )
    monkeypatch.setattr(
        rag_module.ambiguity_analysis_service,
        "analyze",
        lambda **kwargs: SimpleNamespace(is_ambiguous=False),
    )
    monkeypatch.setattr(
        rag_module.langchain_generation_service,
        "generate_from_prompt",
        lambda **kwargs: (
            "Employees must obtain manager approval. [Source 1]"
        ),
    )

    result = rag_module.rag_service.generate(
        "What approval is required?",
        organization_id=9,
        limit=2,
    )

    assert result.answer == (
        "Employees must obtain manager approval. [Source 1]"
    )
    assert len(result.sources) == 1
