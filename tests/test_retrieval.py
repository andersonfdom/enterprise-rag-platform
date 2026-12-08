from pathlib import Path

import pytest

from enterprise_rag_platform.evaluation import evaluate_all
from enterprise_rag_platform.retrieval import RunbookRetriever

RUNBOOKS = Path(__file__).resolve().parents[1] / "data" / "runbooks"


@pytest.fixture(scope="module")
def retriever():
    return RunbookRetriever.from_directory(RUNBOOKS)


def test_loads_sample_runbook_chunks(retriever):
    assert len(retriever.chunks) == 18
    assert {chunk.document_id for chunk in retriever.chunks} == {
        "database-failover",
        "kafka-consumer-lag",
        "kubernetes-crashloop",
        "payment-api-timeout",
        "cache-stampede",
        "deployment-rollback",
    }


@pytest.mark.parametrize("method", ["keyword", "hybrid_tfidf"])
def test_search_finds_database_failover(retriever, method):
    results = retriever.search(
        "primary database replica promotion after outage", method=method
    )
    assert results
    assert results[0].chunk.document_id == "database-failover"


def test_evaluation_returns_both_methods(retriever):
    metrics = evaluate_all(retriever)
    assert set(metrics) == {"keyword", "hybrid_tfidf"}
    for result in metrics.values():
        assert result["questions"] == 8
        assert 0.0 <= result["mrr"] <= 1.0
        assert 0.0 <= result["recall_at_3"] <= 1.0


def test_invalid_method_is_rejected(retriever):
    with pytest.raises(ValueError):
        retriever.search("database outage", method="embeddings")
