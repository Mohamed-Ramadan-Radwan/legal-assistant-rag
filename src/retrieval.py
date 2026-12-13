from typing import List, Tuple

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from sentence_transformers import CrossEncoder

from langchain_classic.retrievers import BM25Retriever, EnsembleRetriever

from .config import EMBEDDING_MODEL, INDEX_DIR, RERANKER_MODEL, RETRIEVER_K, HYBRID_WEIGHTS, RERANK_MAX_LENGTH
from .data_loader import build_documents


class HybridLegalRetriever:
    def __init__(self):
        embedding_model = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
        self.vectordb = FAISS.load_local(
            str(INDEX_DIR),
            embedding_model,
            allow_dangerous_deserialization=True,
        )

        documents = build_documents()
        bm25 = BM25Retriever.from_documents(documents)
        bm25.k = RETRIEVER_K
        faiss_retriever = self.vectordb.as_retriever(search_kwargs={"k": RETRIEVER_K})
        self.ensemble = EnsembleRetriever(
            retrievers=[bm25, faiss_retriever],
            weights=list(HYBRID_WEIGHTS),
        )
        self.reranker = CrossEncoder(RERANKER_MODEL, max_length=RERANK_MAX_LENGTH)

    def retrieve(self, question: str, k: int = 7) -> List[Tuple[object, float]]:
        candidates = self.ensemble.invoke(question)[:RETRIEVER_K]
        if not candidates:
            return []

        pairs = [(question, doc.page_content) for doc in candidates]
        scores = self.reranker.predict(pairs)
        ranked = sorted(zip(scores, candidates), key=lambda x: x[0], reverse=True)

        seen = set()
        results = []
        for score, doc in ranked:
            meta = doc.metadata
            art_id = meta.get("article_label") or str(meta["article"])
            key = (meta["law_number"], meta["year"], meta["document"], art_id)
            if key in seen:
                continue
            seen.add(key)
            results.append((doc, float(score)))
            if len(results) == k:
                break
        return results
