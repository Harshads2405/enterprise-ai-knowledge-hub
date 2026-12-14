import sys
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest


retrieval_pipeline_module = MagicMock()
retrieval_pipeline_module.retrieval_pipeline = MagicMock()

sys.modules["app.services.retrieval.retrieval_pipeline"] = retrieval_pipeline_module

from app.services.agents.tools import (
    AGENT_TOOL_METADATA,
    query_database,
    search_knowledge_base,
)

sys.modules.pop("app.services.retrieval.retrieval_pipeline", None)

def test_search_knowledge_base_is_langchain_tool():
    assert search_knowledge_base.name == "search_knowledge_base"
    assert search_knowledge_base.description
    assert search_knowledge_base.args_schema is not None


def test_search_knowledge_base_rejects_empty_query():
    with pytest.raises(
        ValueError,
        match="Knowledge-base search query cannot be empty.",
    ):
        search_knowledge_base.func(
            query="",
            runtime=SimpleNamespace(state={"organization_id": 7}),
        )


def test_search_knowledge_base_rejects_invalid_limit():
    with pytest.raises(
        ValueError,
        match="Knowledge-base search limit must be at least 1.",
    ):
        search_knowledge_base.func(
            query="employee leave policy",
            runtime=SimpleNamespace(state={"organization_id": 7}),
            limit=0,
        )


@patch(
    "app.services.agents.tools.retrieval_pipeline.retrieve"
)
def test_search_knowledge_base_delegates_to_retrieval_pipeline(
    mock_retrieve,
):
    mock_retrieve.return_value = []

    result = search_knowledge_base.func(
        query="employee leave policy",
        runtime=SimpleNamespace(state={"organization_id": 7}),
        limit=3,
        department="HR",
        document_type="policy",
        version="v1",
        access_level="internal",
    )

    assert result == []

    mock_retrieve.assert_called_once_with(
        search_queries=["employee leave policy"],
        organization_id=7,
        limit=3,
        department="HR",
        document_type="policy",
        version="v1",
        access_level="internal",
    )


def test_search_knowledge_base_is_read_only():
    metadata = AGENT_TOOL_METADATA[
        search_knowledge_base.name
    ]

    assert metadata.requires_confirmation is False


def test_query_database_is_langchain_tool():
    assert query_database.name == "query_database"


def test_query_database_rejects_empty_query():
    with pytest.raises(ValueError, match="Database query cannot be empty"):
        query_database.invoke({"query": ""})


def test_query_database_is_read_only():
    metadata = AGENT_TOOL_METADATA[
        query_database.name
    ]

    assert metadata.requires_confirmation is False
