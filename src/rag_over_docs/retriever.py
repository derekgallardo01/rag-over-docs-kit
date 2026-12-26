"""Lightweight first-pass BM25 lexical retriever over DocumentChunks."""

from __future__ import annotations

import math
import re
from collections import Counter

from rag_over_docs.models import DocumentChunk, RetrievalHit

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "have", "has", "had", "what", "how", "when", "where", "who", "which", "does",
    "can", "you", "your", "our", "into", "over", "after", "before", "about",
    "is", "in", "on", "at", "to", "of", "by", "an", "or", "be", "as", "it",
}


def tokenize(text: str) -> list[str]:
    return [
        tok
        for tok in re.findall(r"[a-z0-9]+", text.lower())
        if len(tok) > 1 and tok not in STOPWORDS
    ]


class BM25Retriever:
    """Deterministic BM25 retriever (zero external ML runtime dependencies)."""

    def __init__(self, chunks: list[DocumentChunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self._docs_tokens = [tokenize(f"{c.doc_title} {c.heading} {c.text}") for c in chunks]
        self._doc_freqs: Counter[str] = Counter()
        for tokens in self._docs_tokens:
            for tok in set(tokens):
                self._doc_freqs[tok] += 1
        total_len = sum(len(t) for t in self._docs_tokens)
        self._avgdl = (total_len / len(self._docs_tokens)) if self._docs_tokens else 1.0

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievalHit]:
        q_tokens = tokenize(query)
        if not q_tokens or not self.chunks:
            return []

        n_docs = len(self.chunks)
        scored: list[tuple[float, DocumentChunk]] = []
        for chunk, d_tokens in zip(self.chunks, self._docs_tokens):
            counts = Counter(d_tokens)
            dl = len(d_tokens) or 1
            score = 0.0
            for tok in q_tokens:
                tf = counts.get(tok, 0)
                if tf == 0:
                    continue
                df = self._doc_freqs.get(tok, 0)
                idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self._avgdl))
                score += idf * (tf * (self.k1 + 1.0)) / denom
            if score > 0:
                scored.append((round(score, 4), chunk))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            RetrievalHit(chunk=chunk, first_pass_score=score, first_pass_rank=rank)
            for rank, (score, chunk) in enumerate(scored[:top_k], start=1)
        ]
