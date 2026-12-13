from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = Path(
    os.getenv("LEGAL_DATA_DIR", BASE_DIR / "data" / "laws")
)

INDEX_DIR = Path(
    os.getenv("LEGAL_INDEX_DIR", BASE_DIR / "legal_index")
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/paraphrase-multilingual-mpnet-base-v2",
)

RERANKER_MODEL = os.getenv(
    "RERANKER_MODEL",
    "cross-encoder/ms-marco-MiniLM-L-6-v2",
)

# =========================
# LLM
# =========================

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
LLM_MODEL = os.getenv(
    "LLM_MODEL",
    "gemini-2.5-flash",
)

# =========================
# Retrieval
# =========================

HYBRID_WEIGHTS = (0.3, 0.7)
RETRIEVER_K = 10
DEFAULT_TOP_K = 7
RERANK_MAX_LENGTH = 512
MAX_NEW_TOKENS = 600

DEVICE = os.getenv("LEGAL_DEVICE", "auto")

PERSONAL_STATUS_DATES = {
    (25, 1920): "1920-07-15",
    (25, 1929): None,
    (1, 2000): None,
    (10, 2004): None,
    (11, 2004): None,
}