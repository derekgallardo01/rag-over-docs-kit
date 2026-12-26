"""Query-aware second-pass re-ranker reordering first-pass retrieval hits."""

from __future__ import annotations

from rag_over_docs.models import RetrievalHit
from rag_over_docs.retriever import tokenize


class QueryAwareReranker:
    """Combines normalized BM25 score with term coverage, heading alignment & exact phrase match.

    In production, swap this class for Cohere Rerank, BGE-Reranker, or an LLM cross-encoder.
    """

    def rerank(self, query: str, hits: list[RetrievalHit], top_k: int = 3) -> list[RetrievalHit]:
        if not hits:
            return []

        q_tokens = tokenize(query)
        q_set = set(q_tokens)
        q_bigrams = {
            f"{q_tokens[i]} {q_tokens[i + 1]}" for i in range(max(0, len(q_tokens) - 1))
        }
        max_bm25 = max(h.first_pass_score for h in hits) or 1.0

        rescored: list[tuple[float, RetrievalHit]] = []
        for hit in hits:
            norm_bm25 = hit.first_pass_score / max_bm25
            title_heading_tokens = set(tokenize(f"{hit.chunk.doc_title} {hit.chunk.heading}"))
            body_tokens = set(tokenize(hit.chunk.text))
            combined = title_heading_tokens | body_tokens

            coverage = (len(q_set & combined) / len(q_set)) if q_set else 0.0
            heading_align = (len(q_set & title_heading_tokens) / len(q_set)) if q_set else 0.0

            joined_text = f"{hit.chunk.doc_title} {hit.chunk.heading} {hit.chunk.text}".lower()
            phrase_hits = sum(1 for bg in q_bigrams if bg in joined_text)
            phrase_boost = (phrase_hits / len(q_bigrams)) if q_bigrams else 0.0

            final_score = round(
                0.35 * norm_bm25 + 0.30 * coverage + 0.20 * heading_align + 0.15 * phrase_boost,
                4,
            )
            rescored.append((final_score, hit))

        rescored.sort(key=lambda item: item[0], reverse=True)
        out: list[RetrievalHit] = []
        for rank, (score, hit) in enumerate(rescored[:top_k], start=1):
            out.append(
                hit.model_copy(update={"rerank_score": score, "rerank_rank": rank})
            )
        return out
