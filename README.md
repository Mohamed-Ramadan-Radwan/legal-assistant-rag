# ⚖️ ميزان — Egyptian Legal RAG Assistant

This project is the notebook converted into a Python/Streamlit project while preserving its main pipeline:

`JSON laws → FAISS + BM25 hybrid retrieval → CrossEncoder reranking → Mistral-Nemo generation → Streamlit UI`

## 1. Project structure

```text
legal-assistant/
├── app.py
├── build_index.py
├── requirements.txt
├── .env.example
├── data/
│   └── laws/                 # put the notebook's JSON law files here
├── legal_index/              # generated FAISS index
└── src/
    ├── config.py
    ├── data_loader.py
    ├── indexer.py
    ├── retrieval.py
    ├── prompts.py
    ├── llm.py
    └── rag.py
```

## 2. Put your legal data in `data/laws/`

Use the same JSON files from the notebook:

- `labor_law_14_2025_structured.json`
- `civil_law_code_131_1948_structured.json`
- `consumer_law_181_2018_structured.json`
- `Personal Status Law.json`

The project expects the same article fields used by the notebook, including `law_name`, `law_number`, `year`, `article`, `text`, `document`, `source`, and `status`.

## 3. Install

Create a virtual environment, then:

```bash
pip install -r requirements.txt
```

For GPU/CUDA PyTorch, install the appropriate PyTorch build for your CUDA version before installing/running the rest if needed.

## 4. Build the FAISS index

From the project root:

```bash
python build_index.py
```

This creates the files under `legal_index/`.

## 5. Run the interface

```bash
streamlit run app.py
```

## Important model note

`mistralai/Mistral-Nemo-Instruct-2407` is a large model. The original notebook loaded it with `device_map="auto"` on Kaggle GPUs. A local CPU-only machine will be extremely slow and may not have enough RAM. A GPU setup is strongly recommended.

## Notebook-to-project mapping

| Notebook section | Project file |
|---|---|
| Law registry + JSON loading | `src/data_loader.py` |
| FAISS index | `src/indexer.py` |
| BM25 + FAISS ensemble | `src/retrieval.py` |
| CrossEncoder | `src/retrieval.py` |
| Mistral loading/generation | `src/llm.py` |
| Legal prompt | `src/prompts.py` |
| Full RAG pipeline | `src/rag.py` |
| Streamlit interface | `app.py` |
| Deployment/install cells | `requirements.txt` + README |

The Kaggle-only paths (`/kaggle/input`, `/kaggle/working`) and ngrok deployment cells were removed from the application and replaced with portable local paths.
