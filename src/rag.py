from .retrieval import HybridLegalRetriever
from .llm import LegalLLM
from .prompts import build_prompt
from .config import DEFAULT_TOP_K


class LegalRAG:
    def __init__(self):
        self.retriever = HybridLegalRetriever()
        self.llm = LegalLLM()

    def ask(
        self,
        question: str,
        language: str = "عربي فصيح",
        k: int = DEFAULT_TOP_K,
    ):
        # 1. Hybrid Retrieval + Reranking
        results = self.retriever.retrieve(
            question,
            k=k
        )

        # 2. No relevant results
        if not results:
            return (
                "لم أجد معلومات كافية للإجابة عن هذا السؤال.",
                []
            )

        # 3. Build prompt directly from retrieved documents
        prompt = build_prompt(
            question=question,
            scored_docs=results,
            language=language,
        )

        # 4. Generate answer
        answer = self.llm.generate(prompt)

        # 5. Return answer + results
        return answer, results