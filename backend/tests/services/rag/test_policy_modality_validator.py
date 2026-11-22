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


def test_rejects_may_strengthened_to_must():
    validator = PolicyModalityValidator()
    results = [
        make_result(
            "Employees may request remote work "
            "with manager approval."
        )
    ]

    result = validator.validate(
        "Employees must request remote work "
        "with manager approval. [Source 1]",
        results,
    )

    assert result.is_valid is False
    assert result.violations


def test_rejects_can_strengthened_to_must():
    validator = PolicyModalityValidator()
    results = [
        make_result(
            "Employees can request reimbursement "
            "for approved travel expenses."
        )
    ]

    result = validator.validate(
        "Employees must request reimbursement "
        "for approved travel expenses. [Source 1]",
        results,
    )

    assert result.is_valid is False
    assert result.violations


def test_rejects_mandatory_claim_when_all_cited_sources_are_permissions():
    validator = PolicyModalityValidator()

    results = [
        make_result(
            "Employees may request remote work "
            "with manager approval."
        ),
        make_result(
            "Employees can request remote work "
            "with manager approval."
        ),
    ]

    result = validator.validate(
        "Employees must request remote work "
        "with manager approval. [Source 1] [Source 2]",
        results,
    )

    assert result.is_valid is False
    assert result.violations


def test_accepts_mandatory_claim_when_one_cited_source_supports_it():
    validator = PolicyModalityValidator()

    results = [
        make_result(
            "Employees may request remote work "
            "with manager approval."
        ),
        make_result(
            "Employees must request remote work "
            "with manager approval."
        ),
    ]

    result = validator.validate(
        "Employees must request remote work "
        "with manager approval. [Source 1] [Source 2]",
        results,
    )

    assert result.is_valid is True
    assert result.violations == []


def test_rejects_mandatory_claim_when_citation_has_no_matching_source():
    validator = PolicyModalityValidator()

    results = [
        make_result(
            "Employees may request remote work "
            "with manager approval."
        )
    ]

    result = validator.validate(
        "Employees must submit annual compliance "
        "certification. [Source 1]",
        results,
    )

    assert result.is_valid is False
    assert result.violations


def test_rejects_mandatory_claim_with_unrelated_citation():
    validator = PolicyModalityValidator()

    results = [
        make_result(
            "Employees must submit travel receipts "
            "within thirty days."
        )
    ]

    result = validator.validate(
        "Employees must obtain security clearance "
        "before accessing confidential systems. [Source 1]",
        results,
    )

    assert result.is_valid is False
    assert result.violations


def test_rejects_mandatory_claim_when_strongest_match_is_recommendation():
    validator = PolicyModalityValidator()

    results = [
        make_result(
            "Employees should obtain manager approval "
            "before working remotely. "
            "Remote work requests must be submitted "
            "through the approved request process."
        )
    ]

    result = validator.validate(
        "Employees must obtain manager approval "
        "before working remotely. [Source 1]",
        results,
    )

    assert result.is_valid is False
    assert result.violations


def test_rejects_mandatory_claim_when_unrelated_requirement_has_higher_overlap():
    validator = PolicyModalityValidator()

    results = [
        make_result(
            "Expense claims should include valid receipts "
            "and supporting documentation. "
            "Employees must submit travel expense claims "
            "after completing a business trip."
        )
    ]

    result = validator.validate(
        "Expense claims must include valid receipts "
        "and supporting documentation. [Source 1]",
        results,
    )

    assert result.is_valid is False
    assert result.violations


def test_accepts_mandatory_claim_when_matching_requirement_is_supported():
    validator = PolicyModalityValidator()

    results = [
        make_result(
            "Employees should obtain manager approval "
            "before working remotely. "
            "Employees must obtain manager approval "
            "before accessing restricted systems."
        )
    ]

    result = validator.validate(
        "Employees must obtain manager approval "
        "before accessing restricted systems. [Source 1]",
        results,
    )

    assert result.is_valid is True
    assert result.violations == []
