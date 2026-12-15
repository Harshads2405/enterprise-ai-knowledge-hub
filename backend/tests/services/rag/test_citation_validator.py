from app.services.rag.citation_validator import CitationValidator


def test_normalizes_common_model_citation_formats():
    validator = CitationValidator()

    answer = validator.normalize(
        "Leave is approved by managers 【Source 1, Source 2】."
    )

    assert answer == (
        "Leave is approved by managers [Source 1] [Source 2]."
    )


def test_rejects_citations_that_are_not_in_context():
    validator = CitationValidator()

    result = validator.validate(
        "The policy requires approval. [Source 4]",
        results=[object(), object(), object()],
    )

    assert result.is_valid is False
    assert result.invalid_source_numbers == [4]
