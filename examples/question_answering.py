"""Batch question-answering demo against the bundled enterprise markdown corpus.

Run:
    python examples/question_answering.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rag_over_docs import RAGPipeline

SAMPLE_QUESTIONS = [
    "What is the P1 incident response SLA and War Room requirement?",
    "How long are security audit logs retained in cold storage?",
    "What is the annual home-office expense stipend for remote employees?",
    "When do inactive Entra ID guest accounts expire?",
    "Why must production RAG pipelines pair retrieval with a re-ranker?",
    "What is the current stock price of Mars Mining Corp?",
]


def run_batch(questions: list[str] | None = None) -> list[dict]:
    pipeline = RAGPipeline()
    batch = questions or SAMPLE_QUESTIONS
    results: list[dict] = []

    print("=" * 72)
    print("RAG-OVER-DOCS KIT — CITATION-FIRST BATCH Q&A DEMO")
    print("=" * 72)
    for idx, q in enumerate(batch, start=1):
        res = pipeline.answer(q)
        top = res.hits[0] if res.hits else None
        print(f"\n[Q{idx}] {q}")
        if res.refused:
            print(f"  -> REFUSED: {res.answer}")
        else:
            print(
                f"  -> Top Source: {top.chunk.doc_id}#{top.chunk.heading} "
                f"(bm25_rank={top.first_pass_rank} -> rerank_rank={top.rerank_rank}, score={top.rerank_score})"
            )
            print(f"  -> Answer: {res.answer}")
            print(f"  -> Citations: {len(res.citations)} ({', '.join(c.doc_id for c in res.citations)})")
        results.append(
            {
                "query": q,
                "refused": res.refused,
                "top_doc": res.citations[0].doc_id if res.citations else None,
                "citation_count": len(res.citations),
            }
        )
    print("\n" + "=" * 72)
    return results


if __name__ == "__main__":
    run_batch()
