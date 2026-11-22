from types import SimpleNamespace

from app.services.rag.policy_modality_validator import (
    PolicyModalityValidator,
)


def make_result(content):
    return SimpleNamespace(
        chunk=SimpleNamespace(content=content),
        compressed_content=content,
    )


def test_rejects_should_strengthened_to_must():
    validator = PolicyModalityValidator()
    results = [
        make_result(
            "Employees should obtain manager approval "
            "before working remotely."
        )
    ]

    result = validator.validate(
        "Employees must obtain manager approval "
        "before working remotely. [Source 1]",
        results,
    )

    assert result.is_valid is False
    assert result.violations


def test_rejects_should_strengthened_to_requires():
    validator = PolicyModalityValidator()
    results = [
        make_result(
            "Employees should include valid receipts "
            "with expense claims."
        )
    ]

    result = validator.validate(
        "Expense claims require valid receipts. [Source 1]",
        results,
    )

    assert result.is_valid is False


def test_accepts_mandatory_source_requirement():
    validator = PolicyModalityValidator()
    results = [
        make_result(
            "Employees must submit leave requests "
            "before taking leave."
        )
    ]

    result = validator.validate(
        "Employees must submit leave requests "
        "before taking leave. [Source 1]",
        results,
    )

    assert result.is_valid is True
    assert result.violations == []


def test_does_not_reject_recommendation_answer():
    validator = PolicyModalityValidator()
    results = [
        make_result(
            "Employees should obtain manager approval "
            "before working remotely."
        )
    ]

    result = validator.validate(
        "Employees should obtain manager approval "
        "before working remotely. [Source 1]",
        results,
    )

    assert result.is_valid is True


def test_ignores_unrelated_uncited_statement():
    validator = PolicyModalityValidator()
    results = [
        make_result(
            "Employees should obtain manager approval "
            "before working remotely."
        )
    ]

    result = validator.validate(
        "All employees must follow company policy.",
        results,
    )

    assert result.is_valid is True

def test_rejects_unsupported_mandatory_claim_with_citation():
    validator = PolicyModalityValidator()

    results = [
        make_result(
            "Employees should obtain manager approval "
            "before working remotely."
        )
    ]

    result = validator.validate(
        "Employees must submit approval forms. [Source 1]",
        results,
    )

    assert result.is_valid is False
    assert result.violations