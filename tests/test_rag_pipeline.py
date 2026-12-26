"""9 focused pytest tests covering chunking, BM25, re-ranking, citations, refusals & golden evals."""

from __future__ import annotations

from pathlib import Path

from evals.run_evals import run_evals
from examples.question_answering import run_batch
from rag_over_docs import DocumentChunk, RAGPipeline, RetrievalHit
from rag_over_docs.chunker import load_markdown_corpus
from rag_over_docs.reranker import QueryAwareReranker

CORPUS_DIR = Path(__file__).resolve().parents[1] / "corpus"


def test_01_loads_markdown_corpus_with_headings_and_urls() -> None:
    chunks = load_markdown_corpus(CORPUS_DIR)
    assert len(chunks) >= 10
    assert all(c.source_url.startswith("https://") for c in chunks)
    assert len({c.doc_id for c in chunks}) == 5


def test_02_bm25_retrieves_relevant_incident_sla_chunk() -> None:
    pipeline = RAGPipeline()
    hits = pipeline.retriever.retrieve("P1 incident response 15-minute SLA", top_k=3)
    assert len(hits) >= 1
    assert hits[0].chunk.doc_id == "incident_response_sla"


def test_03_reranker_promotes_heading_and_phrase_match() -> None:
    generic = DocumentChunk(
        chunk_id="a#1",
        doc_id="generic",
        doc_title="General Notes",
        heading="Misc",
        text="We discussed guest access and security briefly.",
        source_url="https://example.com/a",
    )
    exact = DocumentChunk(
        chunk_id="b#1",
        doc_id="exact",
        doc_title="Guest Account Governance",
        heading="Guest Account Governance",
        text="External guest accounts expire after 90 days of inactivity.",
        source_url="https://example.com/b",
    )
    hits = [
        RetrievalHit(chunk=generic, first_pass_score=4.2, first_pass_rank=1),
        RetrievalHit(chunk=exact, first_pass_score=3.9, first_pass_rank=2),
    ]
    reranked = QueryAwareReranker().rerank("guest account governance expire", hits, top_k=2)
    assert reranked[0].chunk.doc_id == "exact"
    assert reranked[0].rerank_rank == 1
    assert reranked[0].first_pass_rank == 2


def test_04_answer_includes_inline_citation_and_url() -> None:
    pipeline = RAGPipeline()
    result = pipeline.answer("What is the annual home-office expense stipend?")
    assert result.refused is False
    assert "[remote_expense_policy]" in result.answer
    assert result.citations[0].source_url.endswith("remote_expense_policy.md")


def test_05_refuses_out_of_corpus_question_with_zero_citations() -> None:
    pipeline = RAGPipeline()
    result = pipeline.answer("What is the weather forecast on Jupiter tomorrow?")
    assert result.refused is True
    assert result.citations == []


def test_06_empty_query_refuses_safely() -> None:
    pipeline = RAGPipeline()
    result = pipeline.answer("   ")
    assert result.refused is True
    assert result.hits == []


def test_07_returns_bounded_citation_count() -> None:
    pipeline = RAGPipeline()
    result = pipeline.answer("security audit logs cold storage retention")
    assert 1 <= len(result.citations) <= 2


def test_08_golden_eval_suite_passes_100_percent() -> None:
    summary = run_evals()
    assert summary["total"] == 10
    assert summary["passed"] == 10


def test_09_batch_question_answering_example_runs_cleanly() -> None:
    results = run_batch()
    assert len(results) == 6
    assert sum(1 for r in results if not r["refused"]) == 5
    assert sum(1 for r in results if r["refused"]) == 1
