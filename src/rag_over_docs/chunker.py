"""Heading-aware markdown loader and chunker with deterministic source URLs."""

from __future__ import annotations

from pathlib import Path

from rag_over_docs.models import DocumentChunk

DEFAULT_REPO_URL = "https://github.com/derekgallardo01/rag-over-docs-kit/blob/main/corpus"


def load_markdown_corpus(
    corpus_dir: Path | str,
    base_url: str = DEFAULT_REPO_URL,
) -> list[DocumentChunk]:
    path = Path(corpus_dir)
    chunks: list[DocumentChunk] = []

    for md_file in sorted(path.glob("*.md")):
        doc_id = md_file.stem
        lines = md_file.read_text(encoding="utf-8").splitlines()
        doc_title = doc_id.replace("_", " ").title()
        heading = "Overview"
        buffer: list[str] = []
        section_idx = 0

        def flush() -> None:
            nonlocal section_idx
            text = " ".join(part.strip() for part in buffer if part.strip()).strip()
            if not text:
                return
            section_idx += 1
            chunks.append(
                DocumentChunk(
                    chunk_id=f"{doc_id}#{section_idx}",
                    doc_id=doc_id,
                    doc_title=doc_title,
                    heading=heading,
                    text=text,
                    source_url=f"{base_url}/{md_file.name}",
                )
            )

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("# "):
                flush()
                buffer = []
                doc_title = stripped[2:].strip()
                heading = doc_title
            elif stripped.startswith("## "):
                flush()
                buffer = []
                heading = stripped[3:].strip()
            else:
                buffer.append(stripped)
        flush()

    return chunks
