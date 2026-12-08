"""FastAPI service for cited runbook retrieval.

The /ask endpoint is extractive: it composes an answer only from retrieved
runbook excerpts and returns citations. It does not call an LLM.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .retrieval import RunbookRetriever

PROJECT_ROOT = Path(__file__).resolve().parents[2]
retriever = RunbookRetriever.from_directory(PROJECT_ROOT / "data" / "runbooks")

app = FastAPI(
    title="Enterprise Runbook Retrieval API",
    description="Local keyword and hybrid TF-IDF retrieval over sample runbooks.",
    version="1.0.0",
)


class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=1000)
    method: Literal["keyword", "hybrid_tfidf"] = "hybrid_tfidf"
    top_k: int = Field(default=3, ge=1, le=10)


class Citation(BaseModel):
    chunk_id: str
    document_id: str
    title: str
    section: str
    excerpt: str
    score: float


class SearchResponse(BaseModel):
    query: str
    method: str
    citations: list[Citation]


class AskResponse(SearchResponse):
    answer: str


def _citations(request: SearchRequest) -> list[Citation]:
    return [
        Citation(
            chunk_id=result.chunk.chunk_id,
            document_id=result.chunk.document_id,
            title=result.chunk.title,
            section=result.chunk.section,
            excerpt=result.chunk.text,
            score=round(result.score, 4),
        )
        for result in retriever.search(
            request.query, method=request.method, top_k=request.top_k
        )
    ]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/search", response_model=SearchResponse)
def search(request: SearchRequest) -> SearchResponse:
    return SearchResponse(
        query=request.query, method=request.method, citations=_citations(request)
    )


@app.post("/ask", response_model=AskResponse)
def ask(request: SearchRequest) -> AskResponse:
    citations = _citations(request)
    if citations:
        answer = " ".join(
            f"{citation.excerpt} [{citation.chunk_id}]" for citation in citations[:2]
        )
    else:
        answer = "No relevant runbook excerpt was found."
    return AskResponse(
        query=request.query,
        method=request.method,
        answer=answer,
        citations=citations,
    )
