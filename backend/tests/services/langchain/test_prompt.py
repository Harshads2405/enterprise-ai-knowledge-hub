from app.services.langchain.prompt import (
    enterprise_rag_prompt,
)
from app.services.rag.prompts.rag_prompt import RAGPromptBuilder

def test_enterprise_rag_prompt_contains_grounding_rules():
    prompt = enterprise_rag_prompt.build()

    messages = prompt.format_messages(
        question="What is the leave policy?",
        context="[Source 1]\nEmployees must submit leave requests.",
    )

    rendered = "\n".join(
        message.content
        for message in messages
    )

    assert "ONLY the information contained" in rendered
    assert "Do not invent" in rendered
    assert "[Source 1]" in rendered
    assert "What is the leave policy?" in rendered
    assert "Employees must submit leave requests." in rendered

def test_prompt_preserves_policy_modality_and_qualifiers():
    prompt = enterprise_rag_prompt.build()

    messages = prompt.format_messages(
        question="What approval is required for remote work?",
        context=(
            "[Source 1]\n"
            "Employees should obtain manager approval before working remotely.\n"
            "[Source 2]\n"
            "Remote work requests must be submitted through the approved process."
        ),
    )

    rendered = "\n".join(
        message.content
        for message in messages
    )

    assert "should" in rendered
    assert "must" in rendered
    assert "Preserve important conditions and qualifiers" in rendered
    assert "Do not strengthen or weaken" in rendered


def test_prompt_requires_claim_specific_citations():
    prompt = enterprise_rag_prompt.build()

    messages = prompt.format_messages(
        question="How is system access granted?",
        context=(
            "[Source 1]\n"
            "Managers should request access through the approved process.\n"
            "[Source 2]\n"
            "The IT team reviews and provisions approved requests."
        ),
    )

    rendered = "\n".join(
        message.content
        for message in messages
    )

    assert "Each citation must support the specific claim" in rendered
    assert "Split compound claims" in rendered
    assert "Do not attach a source to a claim it does not support" in rendered


def test_prompt_prevents_policy_merging_and_unsupported_categories():
    prompt = enterprise_rag_prompt.build()

    messages = prompt.format_messages(
        question="Which business expenses can be reimbursed?",
        context=(
            "[Source 1]\n"
            "Eligible business expenses may be reimbursed "
            "according to the approved reimbursement process.\n"
            "[Source 2]\n"
            "Business travel must be approved before arrangements."
        ),
    )

    rendered = "\n".join(
        message.content
        for message in messages
    )

    assert "Do not combine separate policies" in rendered
    assert "Do not add details merely because they appear in a related source" in rendered
    assert "list only categories" in rendered
    assert "they are not specified" in rendered


def test_prompt_preserves_should_as_recommendation():
    prompt = enterprise_rag_prompt.build()

    messages = prompt.format_messages(
        question="What approval is required for remote work?",
        context=(
            "[Source 1]\n"
            "Employees should obtain manager approval before working remotely."
        ),
    )

    rendered = "\n".join(
        message.content
        for message in messages
    )

    assert "Never turn a recommendation into a" in rendered
    assert "mandatory requirement" in rendered
    assert "must" in rendered
    assert "should" in rendered

def test_prompt_strictly_preserves_obligation_levels():
    prompt = RAGPromptBuilder.SYSTEM_INSTRUCTIONS

    assert "STRICT OBLIGATION-LEVEL PRESERVATION" in prompt
    assert '"should" into "must"' in prompt
    assert "modal verb" in prompt
    assert "mandatory requirement" in prompt


def test_prompt_does_not_infer_mandatory_status_from_question():
    prompt = RAGPromptBuilder.SYSTEM_INSTRUCTIONS

    assert "required" in prompt
    assert "different obligation levels" in prompt
    assert "own citation" in prompt
