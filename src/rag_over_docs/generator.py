"""Citation-first answer synthesis with strict out-of-corpus refusal."""

from __future__ import annotations

from rag_over_docs.models import AnswerResult, Citation, RetrievalHit
from rag_over_docs.retriever import tokenize


class CitedAnswerGenerator:
    """Synthesizes grounded answers with inline [doc_id] citations or refuses cleanly."""

    def __init__(self, min_rerank_score: float = 0.42, min_term_coverage: float = 0.45) -> None:
        self.min_rerank_score = min_rerank_score
        self.min_term_coverage = min_term_coverage

    def generate(self, query: str, reranked_hits: list[RetrievalHit]) -> AnswerResult:
        if not reranked_hits:
            return AnswerResult(
                query=query,
                answer="Insufficient evidence in the bundled corpus to answer this question.",
                refused=True,
                citations=[],
                hits=[],
            )

        top = reranked_hits[0]
        q_set = set(tokenize(query))
        doc_tokens = set(tokenize(f"{top.chunk.doc_title} {top.chunk.heading} {top.chunk.text}"))
        coverage = (len(q_set & doc_tokens) / len(q_set)) if q_set else 0.0
        top_score = top.rerank_score if top.rerank_score is not None else 0.0

        if top_score < self.min_rerank_score or coverage < self.min_term_coverage:
            return AnswerResult(
                query=query,
                answer="Refused: no source document met the minimum relevance and citation threshold.",
                refused=True,
                citations=[],
                hits=reranked_hits,
            )

        citations = [
            Citation(
                doc_id=hit.chunk.doc_id,
                doc_title=hit.chunk.doc_title,
                heading=hit.chunk.heading,
                source_url=hit.chunk.source_url,
                excerpt=hit.chunk.text[:180].rstrip() + ("..." if len(hit.chunk.text) > 180 else ""),
                score=hit.rerank_score or hit.first_pass_score,
            )
            for hit in reranked_hits[:2]
        ]

        answer = f"{top.chunk.text} [{top.chunk.doc_id}]({top.chunk.source_url})"
        return AnswerResult(
            query=query,
            answer=answer,
            refused=False,
            citations=citations,
            hits=reranked_hits,
        )
