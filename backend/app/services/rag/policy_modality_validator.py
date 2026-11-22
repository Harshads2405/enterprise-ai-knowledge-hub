import re
from typing import List, Optional, Set, Tuple

from app.services.retrieval.retrieval_result import RetrievalResult


class PolicyModalityValidationResult:
    def __init__(
        self,
        is_valid: bool,
        violations: List[str],
    ):
        self.is_valid = is_valid
        self.violations = violations


class PolicyModalityValidator:
    CITATION_PATTERN = re.compile(
        r"\[Source\s+(\d+)\]",
        re.IGNORECASE,
    )

    SENTENCE_PATTERN = re.compile(
        r"(?<=[.!?])\s+(?!\[Source\s+\d+\])",
        re.IGNORECASE,
    )

    MANDATORY_PATTERN = re.compile(
        r"\b(?:must|shall|required(?:\s+to)?|is required(?:\s+to)?|"
        r"are required(?:\s+to)?|mandatory|requires?|need(?:s)? to|"
        r"have to|has to)\b",
        re.IGNORECASE,
    )

    RECOMMENDATION_PATTERN = re.compile(
        r"\b(?:should|recommended to|recommend)\b",
        re.IGNORECASE,
    )

    PERMISSION_PATTERN = re.compile(
        r"\b(?:may|can)\b",
        re.IGNORECASE,
    )

    STOP_WORDS: Set[str] = {
        "a", "an", "and", "are", "as", "at", "before",
        "by", "for", "from", "in", "is", "it", "of",
        "on", "or", "that", "the", "their", "this",
        "to", "was", "were", "when", "with",
        "must", "shall", "should", "may", "can",
        "required", "requires", "mandatory",
        "need", "needs", "have", "has",
    }

    def _split_sentences(self, text: str) -> List[str]:
        return [
            sentence.strip()
            for sentence in self.SENTENCE_PATTERN.split(
                text.replace("\n", " ")
            )
            if sentence.strip()
        ]

    def _tokens(self, text: str) -> Set[str]:
        words = set(
            re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
        )
        return words - self.STOP_WORDS

    def _source_content(self, result: RetrievalResult) -> str:
        return (
            result.compressed_content
            or result.chunk.content
            or ""
        )

    def _matching_source_sentences(
        self,
        statement: str,
        results: List[RetrievalResult],
        source_numbers: List[int],
    ) -> List[Tuple[int, str, int]]:
        answer_tokens = self._tokens(
            self.CITATION_PATTERN.sub("", statement)
        )

        matches = []

        for source_number in source_numbers:
            if source_number < 1 or source_number > len(results):
                continue

            content = self._source_content(
                results[source_number - 1]
            )

            for sentence in self._split_sentences(content):
                source_tokens = self._tokens(sentence)
                overlap = len(answer_tokens & source_tokens)

                if overlap >= 2:
                    matches.append(
                        (source_number, sentence, overlap)
                    )

        return matches

    def validate(
        self,
        answer: str,
        results: List[RetrievalResult],
    ) -> PolicyModalityValidationResult:
        violations = []

        if not answer or not results:
            return PolicyModalityValidationResult(
                is_valid=True,
                violations=[],
            )

        for statement in self._split_sentences(answer):
            source_numbers = [
                int(number)
                for number in self.CITATION_PATTERN.findall(
                    statement
                )
            ]

            if not source_numbers:
                continue

            if not self.MANDATORY_PATTERN.search(statement):
                continue

            matches = self._matching_source_sentences(
                statement=statement,
                results=results,
                source_numbers=source_numbers,
            )

            if not matches:
                violations.append(statement)
                continue

            strongest_matches = sorted(
                matches,
                key=lambda item: item[2],
                reverse=True,
            )

            relevant_matches = [
                item
                for item in strongest_matches
                if item[2] >= strongest_matches[0][2]
            ]

            has_mandatory_support = any(
                self.MANDATORY_PATTERN.search(sentence)
                for _, sentence, _ in relevant_matches
            )

            has_recommendation_support = any(
                self.RECOMMENDATION_PATTERN.search(sentence)
                for _, sentence, _ in relevant_matches
            )

            has_permission_support = any(
                self.PERMISSION_PATTERN.search(sentence)
                for _, sentence, _ in relevant_matches
            )

            if (
                (has_recommendation_support or has_permission_support)
                and not has_mandatory_support
            ):
                violations.append(statement)

        return PolicyModalityValidationResult(
            is_valid=not violations,
            violations=violations,
        )



policy_modality_validator = PolicyModalityValidator()
