
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

from app.core.config import get_evaluation_organization_id
from app.services.rag.rag_service import rag_service
from app.services.rag.citation_validator import citation_validator
from app.services.rag.policy_modality_validator import (
    policy_modality_validator,
)
from app.services.langchain.generation import (
    langchain_generation_service,
)
from app.services.llm.llm_metrics_collector import LLMRequestMetricsCollector
from app.services.context_compression.context_compressor import (
    context_compressor,
)

DATASET_PATH = BASE_DIR / "evaluation" / "datasets" / "rag_evaluation.json"

OUTPUT_PATH = (
    BASE_DIR
    / "evaluation"
    / "results"
    / "real_llm_rag_policy_modality_diagnostics_20261122_v2.json"
)

TARGET_IDS = {"hr_remote_002", "finance_expense_002"}


def get_source_diagnostics(answer, results):
    diagnostics = []

    for statement in policy_modality_validator._split_sentences(answer):
        source_numbers = [
            int(number)
            for number in policy_modality_validator.CITATION_PATTERN.findall(
                statement
            )
        ]

        if not source_numbers:
            continue

        answer_tokens = policy_modality_validator._tokens(
            policy_modality_validator.CITATION_PATTERN.sub(
                "", statement
            )
        )

        for source_number in source_numbers:
            if source_number < 1 or source_number > len(results):
                continue

            result = results[source_number - 1]
            content = policy_modality_validator._source_content(result)

            for source_sentence in policy_modality_validator._split_sentences(
                content
            ):
                source_tokens = policy_modality_validator._tokens(
                    source_sentence
                )
                overlap = len(answer_tokens & source_tokens)

                if overlap >= 2:
                    diagnostics.append({
                        "statement": statement,
                        "source_number": source_number,
                        "source_sentence": source_sentence,
                        "token_overlap": overlap,
                        "source_has_mandatory": bool(
                            policy_modality_validator.MANDATORY_PATTERN.search(
                                source_sentence
                            )
                        ),
                        "source_has_recommendation": bool(
                            policy_modality_validator.RECOMMENDATION_PATTERN.search(
                                source_sentence
                            )
                        ),
                        "source_has_permission": bool(
                            policy_modality_validator.PERMISSION_PATTERN.search(
                                source_sentence
                            )
                        ),
                    })

    return diagnostics


def main():
    if OUTPUT_PATH.exists():
        raise FileExistsError(
            "Diagnostic report already exists: {}".format(OUTPUT_PATH)
        )

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    cases = [
        case for case in dataset
        if case["id"] in TARGET_IDS
    ]

    if len(cases) != len(TARGET_IDS):
        raise RuntimeError("Expected evaluation cases were not found.")

    organization_id = get_evaluation_organization_id()

    if organization_id != 9:
        raise RuntimeError("Expected evaluation organization ID 9.")

    report = []

    for case in cases:
        print("\nRunning:", case["id"])

        captured = {
            "original_answer": None,
            "compressed_results": None,
        }

        original_generate = (
            langchain_generation_service.generate_from_prompt
        )
        original_compress = context_compressor.compress

        def capture_answer(*args, **kwargs):
            answer = original_generate(*args, **kwargs)
            captured["original_answer"] = answer
            return answer

        def capture_compression(*args, **kwargs):
            results = original_compress(*args, **kwargs)
            captured["compressed_results"] = results
            return results

        langchain_generation_service.generate_from_prompt = capture_answer
        context_compressor.compress = capture_compression

        try:
            with LLMRequestMetricsCollector() as collector:
                response = rag_service.generate(
                    question=case["question"],
                    organization_id=organization_id,
                )
        finally:
            langchain_generation_service.generate_from_prompt = (
                original_generate
            )
            context_compressor.compress = original_compress

        original_answer = captured["original_answer"] or ""
        results = captured["compressed_results"] or []

        citation_result = citation_validator.validate(
            answer=original_answer,
            results=results,
        )

        policy_result = policy_modality_validator.validate(
            answer=original_answer,
            results=results,
        )

        result = {
            "id": case["id"],
            "question": case["question"],
            "expected_answer": case["expected_answer"],
            "original_llm_answer": original_answer,
            "final_answer": response.answer,
            "citation_validation": {
                "is_valid": citation_result.is_valid,
                "cited_source_numbers": (
                    citation_result.cited_source_numbers
                ),
                "invalid_source_numbers": (
                    citation_result.invalid_source_numbers
                ),
            },
            "policy_validation": {
                "is_valid": policy_result.is_valid,
                "violations": policy_result.violations,
            },
            "source_matches": get_source_diagnostics(
                original_answer,
                results,
            ),
            "retrieved_results": [
                {
                    "document_id": getattr(
                        result.chunk, "document_id", None
                    ),
                    "chunk_id": getattr(result.chunk, "id", None),
                    "compressed_content": result.compressed_content,
                    "chunk_content": result.chunk.content,
                }
                for result in results
            ],
            "llm_call_count": len(collector.metrics),
            "llm_failed_calls": sum(
                1 for metric in collector.metrics
                if not metric.success
            ),
        }

        report.append(result)

        print("Original answer:", original_answer)
        print("Final answer:", response.answer)
        print("Citation valid:", citation_result.is_valid)
        print("Policy valid:", policy_result.is_valid)
        print("Policy violations:", policy_result.violations)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "x", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print("\nDiagnostic report saved:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
