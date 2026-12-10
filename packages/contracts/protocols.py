"""Dependency-inversion boundaries; implementations live in services, not contracts."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

from .models import ChunkRecord, DocumentRecord, FeedbackEvent, RetrievedChunk, RetrievalRequest


@runtime_checkable
class DocumentRepository(Protocol):
    async def upsert_document(self, document: DocumentRecord) -> None: ...

    async def get_document(self, document_id: str) -> DocumentRecord | None: ...

    async def upsert_chunks(self, chunks: Sequence[ChunkRecord]) -> None: ...

    async def record_feedback(self, feedback: FeedbackEvent) -> None: ...


@runtime_checkable
class VectorRepository(Protocol):
    async def upsert(self, chunks: Sequence[ChunkRecord], vectors: Sequence[Sequence[float]]) -> None: ...

    async def delete_document(self, document_id: str) -> None: ...

    async def search(self, request: RetrievalRequest, query_vector: Sequence[float]) -> list[RetrievedChunk]: ...


@runtime_checkable
class EmbeddingProvider(Protocol):
    async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]: ...

    async def embed_query(self, query: str) -> list[float]: ...


@runtime_checkable
class Reranker(Protocol):
    async def rerank(self, query: str, chunks: Sequence[RetrievedChunk]) -> list[RetrievedChunk]: ...


@runtime_checkable
class LLMProvider(Protocol):
    async def complete(self, *, system_prompt: str, user_prompt: str) -> str: ...
