"""Pydantic contracts shared across the independently deployable services."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AccessRole(StrEnum):
    PUBLIC = "public"
    EMPLOYEE = "employee"
    HR = "hr"
    FINANCE = "finance"
    ENGINEERING = "engineering"


class DocumentStatus(StrEnum):
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    DRAFT = "draft"
    ARCHIVED = "archived"


class DocumentRecord(BaseModel):
    """Canonical manifest persisted separately from raw document content."""

    model_config = ConfigDict(extra="forbid")

    document_id: str
    collection_id: str
    title: str
    source_uri: str
    content_sha256: Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
    allowed_roles: set[AccessRole] = Field(min_length=1)
    status: DocumentStatus = DocumentStatus.ACTIVE
    version: str
    supersedes_document_id: str | None = None
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    metadata: dict[str, str] = Field(default_factory=dict)


class ChunkRecord(BaseModel):
    """The immutable unit indexed in Qdrant; text is retained for grounded responses."""

    model_config = ConfigDict(extra="forbid")

    chunk_id: str
    document_id: str
    collection_id: str
    ordinal: int = Field(ge=0)
    text: str = Field(min_length=1)
    content_sha256: Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
    heading_path: list[str] = Field(default_factory=list)
    allowed_roles: set[AccessRole] = Field(min_length=1)
    token_count: int = Field(ge=0)
    metadata: dict[str, str] = Field(default_factory=dict)


class AccessContext(BaseModel):
    """The caller identity passed to retrieval before any candidate search occurs."""

    model_config = ConfigDict(extra="forbid")

    user_id: str
    roles: set[AccessRole] = Field(min_length=1)
    tenant_id: str = "acmecorp"


class RetrievalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(min_length=1, max_length=4_000)
    access: AccessContext
    collection_ids: list[str] | None = None
    limit: int = Field(default=8, ge=1, le=50)
    include_debug: bool = False


class RetrievedChunk(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chunk: ChunkRecord
    dense_score: float | None = None
    sparse_score: float | None = None
    rerank_score: float | None = None
    rank: int = Field(ge=1)


class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_id: str
    chunk_id: str
    title: str
    source_uri: str
    excerpt: str = Field(min_length=1)


class RAGAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answer: str
    citations: list[Citation] = Field(default_factory=list)
    retrieved_chunks: list[RetrievedChunk] = Field(default_factory=list)
    stage_latency_ms: dict[str, float] = Field(default_factory=dict)
    trace_id: str | None = None


class EvalCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    question: str
    access: AccessContext
    expected_document_ids: set[str] = Field(min_length=1)
    reference_answer: str


class FeedbackEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: UUID = Field(default_factory=uuid4)
    user_id: str
    trace_id: str
    helpful: bool
    comment: str | None = Field(default=None, max_length=2_000)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @field_validator("comment")
    @classmethod
    def normalize_comment(cls, value: str | None) -> str | None:
        return value.strip() if value else None
