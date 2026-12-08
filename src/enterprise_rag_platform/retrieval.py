"""Local runbook retrieval with keyword and TF-IDF hybrid methods.

Terminology note: the hybrid method is not an embedding model. It combines
word n-gram TF-IDF, character n-gram TF-IDF, and a small synonym expansion
dictionary. This keeps the project fully local and lightweight while making
the comparison explicit and honest.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
SYNONYMS = {
    "database": ["db", "replica", "primary"],
    "db": ["database", "replica"],
    "outage": ["failure", "failover", "timeout"],
    "failure": ["outage", "error", "crash"],
    "queue": ["kafka", "consumer", "lag", "event"],
    "events": ["kafka", "consumer", "lag"],
    "stale": ["lag", "behind", "cache"],
    "pod": ["kubernetes", "container", "deployment"],
    "pods": ["kubernetes", "container", "deployment"],
    "restart": ["crashloopbackoff", "restarting", "startup"],
    "restarting": ["crashloopbackoff", "restart"],
    "checkout": ["payment", "authorization", "order"],
    "charge": ["payment", "authorization"],
    "charges": ["payment", "authorization"],
    "release": ["deployment", "rollback", "version"],
    "deploy": ["deployment", "release", "rollback"],
    "slow": ["latency", "timeout", "performance"],
    "spike": ["increase", "cpu", "latency"],
}


def tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    document_id: str
    title: str
    section: str
    text: str


@dataclass(frozen=True)
class SearchResult:
    chunk: Chunk
    score: float


def load_chunks(runbooks_dir: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(runbooks_dir.glob("*.md")):
        document_id = path.stem
        title = document_id.replace("-", " ").title()
        section = "Overview"
        buffer: list[str] = []
        section_index = 0

        def flush() -> None:
            nonlocal buffer, section_index
            text = " ".join(buffer).strip()
            if text:
                section_index += 1
                chunks.append(
                    Chunk(
                        chunk_id=f"{document_id}#{section_index}",
                        document_id=document_id,
                        title=title,
                        section=section,
                        text=text,
                    )
                )
            buffer = []

        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if line.startswith("# "):
                title = line[2:].strip()
            elif line.startswith("## "):
                flush()
                section = line[3:].strip()
            elif line:
                buffer.append(line)
        flush()
    if not chunks:
        raise ValueError(f"No runbook chunks found in {runbooks_dir}")
    return chunks


class RunbookRetriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self._texts = [f"{chunk.title} {chunk.section} {chunk.text}" for chunk in chunks]
        self._token_counts = [Counter(tokenize(text)) for text in self._texts]
        self._document_frequency: Counter[str] = Counter()
        for counts in self._token_counts:
            self._document_frequency.update(counts.keys())

        self._word_vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
        self._char_vectorizer = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(3, 5), lowercase=True
        )
        self._word_matrix = self._word_vectorizer.fit_transform(self._texts)
        self._char_matrix = self._char_vectorizer.fit_transform(self._texts)

    @classmethod
    def from_directory(cls, runbooks_dir: Path) -> "RunbookRetriever":
        return cls(load_chunks(runbooks_dir))

    def _keyword_scores(self, query: str) -> np.ndarray:
        """BM25-style lexical scoring without synonym expansion."""
        query_terms = tokenize(query)
        scores = np.zeros(len(self.chunks), dtype=float)
        avg_length = np.mean([sum(counts.values()) for counts in self._token_counts])
        k1, b = 1.5, 0.75
        for term in query_terms:
            df = self._document_frequency.get(term, 0)
            if df == 0:
                continue
            idf = math.log(1 + (len(self.chunks) - df + 0.5) / (df + 0.5))
            for index, counts in enumerate(self._token_counts):
                tf = counts.get(term, 0)
                if tf:
                    length = sum(counts.values())
                    denominator = tf + k1 * (1 - b + b * length / avg_length)
                    scores[index] += idf * (tf * (k1 + 1) / denominator)
        return scores

    @staticmethod
    def _expand_query(query: str) -> str:
        expanded = [query]
        for token in tokenize(query):
            expanded.extend(SYNONYMS.get(token, []))
        return " ".join(expanded)

    def _hybrid_tfidf_scores(self, query: str) -> np.ndarray:
        expanded = self._expand_query(query)
        word_scores = cosine_similarity(
            self._word_vectorizer.transform([expanded]), self._word_matrix
        )[0]
        char_scores = cosine_similarity(
            self._char_vectorizer.transform([expanded]), self._char_matrix
        )[0]
        return 0.75 * word_scores + 0.25 * char_scores

    def search(
        self, query: str, method: str = "hybrid_tfidf", top_k: int = 3
    ) -> list[SearchResult]:
        if not query.strip():
            raise ValueError("query must not be empty")
        if top_k < 1:
            raise ValueError("top_k must be at least 1")
        if method == "keyword":
            scores = self._keyword_scores(query)
        elif method == "hybrid_tfidf":
            scores = self._hybrid_tfidf_scores(query)
        else:
            raise ValueError("method must be 'keyword' or 'hybrid_tfidf'")

        ranked = np.argsort(scores)[::-1][:top_k]
        return [
            SearchResult(chunk=self.chunks[index], score=float(scores[index]))
            for index in ranked
            if scores[index] > 0
        ]
