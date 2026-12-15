
from typing import List, Optional

from app.core.organization import validate_organization_id

from app.schemas.rag.response import (
    RAGResponse,
    ClarificationOption as RAGClarificationOption,
)

from app.services.retrieval.retrieval_result import RetrievalResult

from app.services.query_rewriting.query_rewriter_service import (
    query_rewriter_service,
)

from app.services.context_compression.context_compressor import (
    context_compressor,
)

from app.services.multi_query.multi_query_service import (
    multi_query_service,
)

from app.services.rag.citation_builder import (
    citation_builder,
)

from app.services.rag.prompts.rag_prompt import (
    rag_prompt_builder,
)


from app.services.retrieval.retrieval_pipeline import (
    retrieval_pipeline,
)

from app.services.retrieval.decomposed_retrieval_service import (
    decomposed_retrieval_service,
)

from app.services.query_decomposition.decomposition_decision_service import (
    decomposition_decision_service,
)

from app.services.ambiguity.ambiguity_detector import (
    ambiguity_detector,
)

from app.services.ambiguity.ambiguity_analysis_service import (
    ambiguity_analysis_service,
)

from app.services.ambiguity.clarification_service import (
    clarification_service,
)
from app.services.ambiguity.clarification_resolver import (
    clarification_resolver,
)
from app.services.rag.citation_validator import citation_validator
from app.services.rag.policy_modality_validator import policy_modality_validator
from app.core.config import settings
from app.services.langchain.generation import (
    langchain_generation_service,
)
from app.services.llm.groq_client import (
    groq_client,
)
from app.services.langchain.prompt import (
    enterprise_rag_prompt,
)

class RAGService:

    def retrieve(
        self,
        query: str,
        organization_id: int,
        limit: Optional[int] = None,
        department: Optional[str] = None,
        document_type: Optional[str] = None,
        version: Optional[str] = None,
        access_level: Optional[str] = None,
    ) -> List[RetrievalResult]:

        validate_organization_id(organization_id)

        final_top_k = limit if limit is not None else settings.rag_top_k
        candidate_limit = settings.rag_candidate_limit

        if decomposition_decision_service.should_decompose(query):
            return self.retrieve_with_decomposition(
                query=query,
                organization_id=organization_id,
                limit=final_top_k,
                candidate_limit=candidate_limit,
                department=department,
                document_type=document_type,
                version=version,
                access_level=access_level,
            )

        rewritten_query = query_rewriter_service.rewrite(
            query
        )

        search_query = (
            rewritten_query
            or query
        )

        generated_queries = multi_query_service.generate(
            query=search_query,
            num_queries=3,
        )

        search_queries = [query]

        if (
            search_query.strip().lower()
            != query.strip().lower()
        ):
            search_queries.append(
                search_query
            )

        for generated_query in generated_queries:

            if (
                generated_query.strip().lower()
                != search_query.strip().lower()
            ):
                search_queries.append(
                    generated_query
                )

        return retrieval_pipeline.retrieve(
            search_queries=search_queries,
            organization_id=organization_id,
            limit=final_top_k,
            candidate_limit=candidate_limit,
            department=department,
            document_type=document_type,
            version=version,
            access_level=access_level,
        )

    def retrieve_with_decomposition(
        self,
        query: str,
        organization_id: int,
        limit: int = 5,
        candidate_limit: Optional[int] = None,
        department: Optional[str] = None,
        document_type: Optional[str] = None,
        version: Optional[str] = None,
        access_level: Optional[str] = None,
    ) -> List[RetrievalResult]:

        validate_organization_id(organization_id)

        return decomposed_retrieval_service.retrieve(
            query=query,
            organization_id=organization_id,
            limit=limit,
            candidate_limit=candidate_limit,
            department=department,
            document_type=document_type,
            version=version,
            access_level=access_level,
        )

    def build_context(
            self,
            results: List[RetrievalResult],
    ) -> str:

        if not results:
            return ""

        context_parts = []

        for rank, result in enumerate(
                results,
                start=1,
        ):
            chunk = result.chunk

            source_name = (
                chunk.document.source_name
                if chunk.document
                else "Unknown"
            )

            content = (
                    result.compressed_content
                    or chunk.content
            )

            context_parts.append(
                f"""[Source {rank}]
    Document: {source_name}
    Document ID: {chunk.document_id}
    Chunk ID: {chunk.id}
    Chunk Index: {chunk.chunk_index}

    Content:
    {content}"""
            )

        return "\n\n".join(context_parts)


    def _build_clarification_response(
        self,
        clarification,
    ) -> RAGResponse:

        options = [
            RAGClarificationOption(
                label=option.label,
                topic=option.topic,
            )
            for option in clarification.options
        ]

        return RAGResponse(
            answer="",
            sources=[],
            should_clarify=True,
            clarification_question=(
                clarification.question
            ),
            clarification_options=options,
        )

    def generate(
        self,
        question: str,
        organization_id: int,
        limit: Optional[int] = None,
        department: Optional[str] = None,
        document_type: Optional[str] = None,
        version: Optional[str] = None,
        access_level: Optional[str] = None,
    ) -> RAGResponse:

        validate_organization_id(organization_id)

        results = self.retrieve(
            query=question,
            organization_id=organization_id,
            limit=limit,
            department=department,
            document_type=document_type,
            version=version,
            access_level=access_level,
        )

        if not results:
            return RAGResponse(
                answer=(
                    "I don't have enough information in the provided "
                    "knowledge base to answer that."
                ),
                sources=[],
            )

        explicit_topic = (
            ambiguity_detector.has_explicit_topic(
                question
            )
        )

        ambiguity_analysis = (
            ambiguity_analysis_service.analyze(
                results=results,
                explicit_topic=explicit_topic,
                query=question,
            )
        )

        if ambiguity_analysis.is_ambiguous:

            clarification = (
                clarification_service.build_clarification(
                    query=question,
                    analysis=ambiguity_analysis,
                    results=results,
                )
            )

            if clarification.should_clarify:

                return self._build_clarification_response(
                    clarification
                )

        compressed_results = (
            context_compressor.compress(
                query=question,
                results=results,
            )
        )

        context = self.build_context(
            compressed_results
        )

        if not context:

            return RAGResponse(
                answer=(
                    "I don't have enough information "
                    "in the provided knowledge base "
                    "to answer that."
                ),
                sources=[],
            )

        prompt = enterprise_rag_prompt.build()

        answer = langchain_generation_service.generate_from_prompt(
            prompt=prompt,
            variables={
                "question": question,
                "context": context,
            },
        )

        answer = citation_validator.normalize(answer)

        citation_validation = citation_validator.validate(
            answer=answer,
            results=compressed_results,
        )
        citations = []

        if not citation_validation.is_valid:
            answer = (
                "I couldn't safely verify the source citations for this answer. "
                "Please try the question again."
            )
            citations = []
        else:
            citations = citation_builder.build(
                compressed_results,
                source_numbers=citation_validation.cited_source_numbers,
            )
            policy_validation = policy_modality_validator.validate(
                answer=answer,
                results=compressed_results,
            )

            if not policy_validation.is_valid:
                answer = (
                    "I couldn't safely verify the policy requirements "
                    "in this answer. Please try the question again."
                )

        return RAGResponse(
            answer=answer,
            sources=citations,
        )

    def generate_with_clarification(
            self,
            original_question: str,
            selected_topic: str,
            organization_id: int,
            limit: int = 5,
            department: Optional[str] = None,
            document_type: Optional[str] = None,
            version: Optional[str] = None,
            access_level: Optional[str] = None,
    ) -> RAGResponse:

        validate_organization_id(organization_id)

        resolution = clarification_resolver.resolve(
            original_query=original_question,
            selected_topic=selected_topic,
        )

        return self.generate(
            question=resolution.resolved_query,
            organization_id=organization_id,
            limit=limit,
            department=department,
            document_type=document_type,
            version=version,
            access_level=access_level,
        )


rag_service = RAGService()
