from fastapi.testclient import TestClient

from enterprise_rag_platform.api import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_search_returns_citations():
    response = client.post(
        "/search",
        json={"query": "Kafka consumer lag is growing", "method": "keyword"},
    )
    assert response.status_code == 200
    citations = response.json()["citations"]
    assert citations
    assert citations[0]["document_id"] == "kafka-consumer-lag"
    assert citations[0]["chunk_id"].startswith("kafka-consumer-lag#")


def test_ask_is_extractive_and_cited():
    response = client.post(
        "/ask",
        json={
            "query": "Pods keep restarting and readiness probes fail",
            "method": "hybrid_tfidf",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["citations"]
    assert f"[{payload['citations'][0]['chunk_id']}]" in payload["answer"]
