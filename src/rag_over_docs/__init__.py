"""Citation-first RAG pipeline with query-aware re-ranker and golden evals."""

from rag_over_docs.models import AnswerResult, Citation, DocumentChunk, RetrievalHit
from rag_over_docs.pipeline import RAGPipeline

__all__ = [
    "AnswerResult",
    "Citation",
    "DocumentChunk",
    "RAGPipeline",
    "RetrievalHit",
]
