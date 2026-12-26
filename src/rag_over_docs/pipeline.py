"""End-to-end RAGPipeline orchestrating chunking, BM25, re-ranking, and citations."""

from __future__ import annotations

from pathlib import Path

from rag_over_docs.chunker import load_markdown_corpus
from rag_over_docs.generator import CitedAnswerGenerator
from rag_over_docs.models import AnswerResult, DocumentChunk
from rag_over_docs.reranker import QueryAwareReranker
from rag_over_docs.retriever import BM25Retriever

DEFAULT_CORPUS_DIR = Path(__file__).resolve().parents[2] / "corpus"


class RAGPipeline:
    """Zero-credential local RAG pipeline with citations and strict refusal."""

    def __init__(
        self,
        corpus_dir: Path | str | None = None,
        chunks: list[DocumentChunk] | None = None,
        min_rerank_score: float = 0.42,
        min_term_coverage: float = 0.45,
    ) -> None:
        self.chunks = (
            chunks
            if chunks is not None
            else load_markdown_corpus(corpus_dir or DEFAULT_CORPUS_DIR)
        )
        self.retriever = BM25Retriever(self.chunks)
        self.reranker = QueryAwareReranker()
        self.generator = CitedAnswerGenerator(
            min_rerank_score=min_rerank_score,
            min_term_coverage=min_term_coverage,
        )

    def answer(self, query: str, retrieve_k: int = 5, top_k: int = 3) -> AnswerResult:
        first_pass = self.retriever.retrieve(query, top_k=retrieve_k)
        reranked = self.reranker.rerank(query, first_pass, top_k=top_k)
        return self.generator.generate(query, reranked)
