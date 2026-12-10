"""Public shared contracts for every RAG service."""

from .models import (
    AccessContext,
    AccessRole,
    ChunkRecord,
    Citation,
    DocumentRecord,
    DocumentStatus,
    EvalCase,
    FeedbackEvent,
    RAGAnswer,
    RetrievedChunk,
    RetrievalRequest,
)
from .protocols import DocumentRepository, EmbeddingProvider, LLMProvider, Reranker, VectorRepository

__all__ = [
    "AccessContext",
    "AccessRole",
    "ChunkRecord",
    "Citation",
    "DocumentRecord",
    "DocumentStatus",
    "DocumentRepository",
    "EmbeddingProvider",
    "EvalCase",
    "FeedbackEvent",
    "LLMProvider",
    "RAGAnswer",
    "Reranker",
    "RetrievedChunk",
    "RetrievalRequest",
    "VectorRepository",
]
