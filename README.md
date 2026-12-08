# Enterprise Runbook Retrieval Platform

A local, RAG-ready retrieval portfolio project for enterprise operations runbooks. It compares BM25-style keyword retrieval with a hybrid TF-IDF method, evaluates both on fixed questions, and exposes cited excerpts through FastAPI.

> Terminology: this project does **not** use neural embeddings or an LLM. The hybrid method combines word n-gram TF-IDF, character n-gram TF-IDF, and a small synonym expansion dictionary. The `/ask` endpoint is extractive and composes its answer only from retrieved excerpts with citations.

## Problem

During incidents, engineers need the right runbook section quickly, with evidence they can verify. This project demonstrates the retrieval layer that would sit before an LLM in a production RAG system: document chunking, indexing, ranking, evaluation, and citation-preserving API responses.

## Architecture

```text
Markdown runbooks
      |
      v
Section-aware chunking
      |
      +--> BM25-style keyword retrieval
      |
      +--> Hybrid TF-IDF retrieval
      |      - word 1-2 grams
      |      - character 3-5 grams
      |      - synonym expansion
      |
      v
Ranked chunks with citations
      |
      +--> FastAPI /search
      +--> FastAPI /ask (extractive)
      +--> fixed-question evaluation
```

## Sample corpus

Six original sample runbooks cover database failover, Kafka consumer lag, Kubernetes CrashLoopBackOff, payment API timeouts, cache stampedes, and deployment rollback. Each runbook is split into Symptoms, Response, and Recovery chunks, for 18 chunks total. No real company documents or personal data are included.

## Measured retrieval results

The following results were produced locally by `python scripts/evaluate.py` using 8 fixed questions with one expected document each:

| Method | Hit@1 | Recall@3 | MRR |
| --- | ---: | ---: | ---: |
| Keyword (BM25-style) | 0.7500 | 1.0000 | 0.8750 |
| Hybrid TF-IDF | 1.0000 | 1.0000 | 1.0000 |

These are small-corpus portfolio measurements, not a claim of production retrieval quality.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python scripts/evaluate.py
pytest -q
uvicorn enterprise_rag_platform.api:app --app-dir src --reload
```

Then open `http://127.0.0.1:8000/docs` or call:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "Pods keep restarting and readiness probes fail",
    "method": "hybrid_tfidf",
    "top_k": 3
  }'
```

## Project structure

```text
.
├── data/runbooks/         # original sample Markdown runbooks
├── scripts/evaluate.py
├── src/enterprise_rag_platform/
│   ├── api.py
│   ├── evaluation.py
│   └── retrieval.py
└── tests/
```

## Limitations and next steps

- TF-IDF and synonym expansion cannot capture semantics as broadly as trained embedding models.
- The corpus and evaluation set are intentionally small; production evaluation needs representative incidents, relevance judgments, and failure analysis.
- There is no document ingestion pipeline, access control, vector database, reranker, LLM generation, or feedback loop.
- A production version should add permission-aware indexing, incremental ingestion, hybrid dense/sparse retrieval, reranking, citation verification, observability, and evaluation against real user queries.

## License

MIT
