"""Ingestion orchestration; no retrieval or generation logic belongs here."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from packages.contracts import ChunkRecord, DocumentStatus

from .auditor import AuditReport, audit
from .chunkers import Chunker
from .loader import load_corpus


class DeterministicEmbeddingProvider:
    """Offline 64-dimension adapter for deterministic tests and local Stage 1 ingestion."""

    dimensions = 64

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            values = [0.0] * self.dimensions
            for token in text.lower().split():
                values[int(hashlib.sha256(token.encode()).hexdigest(), 16) % self.dimensions] += 1.0
            norm = sum(value * value for value in values) ** 0.5 or 1.0
            vectors.append([value / norm for value in values])
        return vectors


@dataclass(frozen=True)
class IngestionSummary:
    documents_indexed: int
    chunks_indexed: int
    audit: AuditReport


class IngestionPipeline:
    def __init__(self, chunker: Chunker, manifests: object, vectors: object, embeddings: DeterministicEmbeddingProvider | None = None) -> None:
        self.chunker, self.manifests, self.vectors = chunker, manifests, vectors
        self.embeddings = embeddings or DeterministicEmbeddingProvider()

    def run(self, source_dir: Path) -> IngestionSummary:
        documents = load_corpus(source_dir)
        report = audit(documents)
        chunks: list[ChunkRecord] = []
        indexed_documents = 0
        for loaded in documents:
            self.manifests.upsert_document(loaded.record)
            if loaded.record.status is not DocumentStatus.ACTIVE:
                continue
            indexed_documents += 1
            for ordinal, text_chunk in enumerate(self.chunker.split(loaded.body)):
                chunks.append(ChunkRecord(
                    chunk_id=f"{loaded.record.document_id}:{ordinal}", document_id=loaded.record.document_id,
                    collection_id=loaded.record.collection_id, ordinal=ordinal, text=text_chunk.text,
                    content_sha256=hashlib.sha256(text_chunk.text.encode()).hexdigest(), heading_path=text_chunk.heading_path,
                    allowed_roles=loaded.record.allowed_roles, token_count=len(text_chunk.text.split()),
                    metadata={"source_uri": loaded.record.source_uri, "title": loaded.record.title},
                ))
        self.manifests.upsert_chunks(chunks)
        self.vectors.upsert(chunks, self.embeddings.embed([chunk.text for chunk in chunks]))
        return IngestionSummary(indexed_documents, len(chunks), report)
