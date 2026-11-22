
from langchain_core.prompts import ChatPromptTemplate

from app.services.rag.prompts.rag_prompt import (
    RAGPromptBuilder,
)


class EnterpriseRAGPrompt:
    """LangChain representation of the existing RAG prompt."""

    def __init__(self):
        self.prompt_builder = RAGPromptBuilder()

    def build(
        self,
        question_variable: str = "question",
    ) -> ChatPromptTemplate:
        return ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    self.prompt_builder.SYSTEM_INSTRUCTIONS
                    + """

KNOWLEDGE BASE CONTEXT
======================
{context}""",
                ),
                (
                    "human",
                    f"""USER QUESTION
=============

{{{question_variable}}}

ANSWER
======

Provide a concise answer using only the knowledge-base context above.

POLICY MODALITY PRESERVATION
============================

When answering questions about company policies, preserve the exact
obligation level expressed in the source material.

1. MANDATORY:
   Words such as "must", "shall", "required", and "mandatory"
   indicate an obligation.

2. RECOMMENDATION:
   Words such as "should" and "recommended" indicate guidance
   or a recommendation, not a mandatory obligation.

3. PERMISSION:
   Words such as "may" and "can" indicate permission or possibility,
   not a mandatory obligation.

IMPORTANT RULES:
- Never convert a recommendation into a mandatory requirement.
- Never convert permission into a mandatory requirement.
- Never infer an approval requirement from a general policy statement.
- Do not combine unrelated policy statements to create a new obligation.
- Distinguish between submitting a request and obtaining approval.
- If the source does not establish the requested requirement, say
  that the available policy information does not clearly establish it.
- Do not invent missing policy requirements.

CITATIONS:
Include source references such as [Source 1] immediately after
each factual statement they support.""",
                ),
            ]
        )


enterprise_rag_prompt = EnterpriseRAGPrompt()
