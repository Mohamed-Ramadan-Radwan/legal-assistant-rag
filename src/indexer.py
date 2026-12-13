from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from .config import EMBEDDING_MODEL, INDEX_DIR
from .data_loader import build_documents


def build_and_save_index():
    documents = build_documents()
    embedding_model = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    vectordb = FAISS.from_documents(documents, embedding_model)
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    vectordb.save_local(str(INDEX_DIR))
    return vectordb, documents


if __name__ == "__main__":
    vectordb, documents = build_and_save_index()
    print(f"Index saved to: {INDEX_DIR}")
    print(f"Documents: {len(documents)}")
    print(f"Vectors: {vectordb.index.ntotal}")
