"""Fixed-question retrieval evaluation."""

from __future__ import annotations

from typing import Any

from .retrieval import RunbookRetriever

EVALUATION_QUESTIONS = [
    {
        "question": "The primary database is down and writes are timing out. What should we do?",
        "expected_document": "database-failover",
    },
    {
        "question": "Events are falling behind and dashboards are stale because the queue consumers cannot keep up.",
        "expected_document": "kafka-consumer-lag",
    },
    {
        "question": "Pods keep restarting and readiness checks never pass after a release.",
        "expected_document": "kubernetes-crashloop",
    },
    {
        "question": "Checkout charges are timing out and we are worried about duplicate authorizations.",
        "expected_document": "payment-api-timeout",
    },
    {
        "question": "Cache hit ratio collapsed and database CPU spiked when a popular key expired.",
        "expected_document": "cache-stampede",
    },
    {
        "question": "Error rate rose immediately after deploy. How do we return to the last good version?",
        "expected_document": "deployment-rollback",
    },
    {
        "question": "How should we rebuild the old DB primary after promoting a replica?",
        "expected_document": "database-failover",
    },
    {
        "question": "What should we check before scaling event consumers?",
        "expected_document": "kafka-consumer-lag",
    },
]


def evaluate_method(
    retriever: RunbookRetriever, method: str, top_k: int = 3
) -> dict[str, Any]:
    reciprocal_ranks: list[float] = []
    hits_at_1 = 0
    hits_at_k = 0
    details = []

    for item in EVALUATION_QUESTIONS:
        results = retriever.search(item["question"], method=method, top_k=top_k)
        documents = [result.chunk.document_id for result in results]
        expected = item["expected_document"]
        rank = documents.index(expected) + 1 if expected in documents else None
        reciprocal_ranks.append(1.0 / rank if rank else 0.0)
        hits_at_1 += int(rank == 1)
        hits_at_k += int(rank is not None)
        details.append(
            {
                "question": item["question"],
                "expected_document": expected,
                "retrieved_documents": documents,
                "rank": rank,
            }
        )

    total = len(EVALUATION_QUESTIONS)
    return {
        "method": method,
        "questions": total,
        "hit_at_1": round(hits_at_1 / total, 4),
        f"recall_at_{top_k}": round(hits_at_k / total, 4),
        "mrr": round(sum(reciprocal_ranks) / total, 4),
        "details": details,
    }


def evaluate_all(retriever: RunbookRetriever) -> dict[str, Any]:
    return {
        "keyword": evaluate_method(retriever, "keyword"),
        "hybrid_tfidf": evaluate_method(retriever, "hybrid_tfidf"),
    }
