import json
from pathlib import Path
from typing import List, Dict, Any

from langchain_core.documents import Document

from .config import DATA_DIR, PERSONAL_STATUS_DATES


def load_law_articles(data_dir: Path = DATA_DIR) -> List[Dict[str, Any]]:
    articles = []
    files = sorted(data_dir.glob("*.json"))
    if not files:
        raise FileNotFoundError(
            f"No law JSON files found in {data_dir}. Put the legal JSON files inside data/laws/."
        )

    for path in files:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        for article in data:
            article = dict(article)
            article.setdefault("effective_date", None)
            if article.get("law_number") is not None and article.get("year") is not None:
                article["effective_date"] = article.get("effective_date") or PERSONAL_STATUS_DATES.get(
                    (article["law_number"], article["year"])
                )
            articles.append(article)
    return articles


def article_to_document(article: Dict[str, Any]) -> Document:
    content = f"{article['law_name']} ({article['law_number']}/{article['year']}) - "
    content += f"المادة {article['article']} - "
    if article.get("book"):
        content += f"{article['book']} - "
    if article.get("chapter"):
        content += f"{article['chapter']} - "
    content += article["text"]

    metadata = {
        "law_name": article["law_name"],
        "law_number": article["law_number"],
        "year": article["year"],
        "law_key": (article["law_number"], article["year"]),
        "document": article["document"],
        "article": article["article"],
        "article_label": article.get("article_label"),
        "book": article.get("book"),
        "chapter": article.get("chapter"),
        "source": article.get("source", ""),
        "status": article.get("status", ""),
        "effective_date": article.get("effective_date"),
    }
    return Document(page_content=content, metadata=metadata)


def build_documents(data_dir: Path = DATA_DIR) -> List[Document]:
    return [article_to_document(a) for a in load_law_articles(data_dir)]
