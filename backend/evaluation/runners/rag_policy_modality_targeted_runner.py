import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

from app.core.config import get_evaluation_organization_id
from app.services.rag.rag_service import rag_service
from app.services.llm.llm_metrics_collector import LLMRequestMetricsCollector

DATASET_PATH = BASE_DIR / "evaluation" / "datasets" / "rag_evaluation.json"
OUTPUT_PATH = BASE_DIR / "evaluation" / "results" / "real_llm_rag_policy_modality_guard_targeted_20261122_v2.json"

TARGET_IDS = {"hr_remote_002", "finance_expense_002"}

def main():
    if OUTPUT_PATH.exists():
        raise FileExistsError("Output report already exists: {}".format(OUTPUT_PATH))

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    cases = [case for case in dataset if case["id"] in TARGET_IDS]

    if len(cases) != len(TARGET_IDS):
        raise RuntimeError("Expected evaluation cases were not found.")

    organization_id = get_evaluation_organization_id()

    if organization_id != 9:
        raise RuntimeError("Expected evaluation organization ID 9.")

    results = []

    for case in cases:
        print("\nRunning:", case["id"])
        with LLMRequestMetricsCollector() as collector:
            response = rag_service.generate(
                question=case["question"],
                organization_id=organization_id,
            )

        result = {
            "id": case["id"],
            "question": case["question"],
            "expected_answer": case["expected_answer"],
            "answer": response.answer,
            "should_clarify": response.should_clarify,
            "sources": [
                {
                    "document_id": getattr(source, "document_id", None),
                    "chunk_id": getattr(source, "chunk_id", None),
                }
                for source in response.sources or []
            ],
            "llm_call_count": len(collector.metrics),
            "llm_failed_calls": sum(
                1 for metric in collector.metrics if not metric.success
            ),
        }

        results.append(result)
        print("Answer:", response.answer)
        print("Sources:", result["sources"])
        print("LLM calls:", result["llm_call_count"])

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "x", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)

    print("\nReport saved:", OUTPUT_PATH)

if __name__ == "__main__":
    main()
