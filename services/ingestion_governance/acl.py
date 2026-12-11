"""ACL normalization and the same access predicate used for testable retrieval boundaries."""

from __future__ import annotations

from collections.abc import Iterable

from packages.contracts import AccessContext, AccessRole, ChunkRecord, DocumentRecord


def qdrant_acl_payload(document: DocumentRecord) -> dict[str, object]:
    return {"collection_id": document.collection_id, "allowed_roles": sorted(document.allowed_roles)}


def can_access(allowed_roles: set[AccessRole], access: AccessContext) -> bool:
    return AccessRole.PUBLIC in allowed_roles or bool(allowed_roles & access.roles)


def filter_accessible(chunks: Iterable[ChunkRecord], access: AccessContext) -> list[ChunkRecord]:
    """Pre-retrieval predicate; Stage 2 translates it into a Qdrant server-side filter."""
    return [chunk for chunk in chunks if can_access(chunk.allowed_roles, access)]
