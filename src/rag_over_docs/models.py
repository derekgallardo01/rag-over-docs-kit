"""Pydantic v2 data contracts for chunking, retrieval, re-ranking, and citations."""

from __future__ import annotations

from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    chunk_id: str
    doc_id: str
    doc_title: str
    heading: str
    text: str
    source_url: str


class RetrievalHit(BaseModel):
    chunk: DocumentChunk
    first_pass_score: float
    first_pass_rank: int
    rerank_score: float | None = None
    rerank_rank: int | None = None


class Citation(BaseModel):
    doc_id: str
    doc_title: str
    heading: str
    source_url: str
    excerpt: str
    score: float


class AnswerResult(BaseModel):
    query: str
    answer: str
    refused: bool = False
    citations: list[Citation] = Field(default_factory=list)
    hits: list[RetrievalHit] = Field(default_factory=list)
