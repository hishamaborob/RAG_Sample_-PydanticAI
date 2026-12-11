"""Corpus audit for duplicate content and explicitly superseded documents."""

from __future__ import annotations

from dataclasses import dataclass

from packages.contracts import DocumentStatus

from .loader import LoadedDocument


@dataclass(frozen=True)
class AuditReport:
    duplicate_document_ids: list[list[str]]
    stale_document_ids: list[str]
    invalid_supersession_ids: list[str]


def audit(documents: list[LoadedDocument]) -> AuditReport:
    by_hash: dict[str, list[str]] = {}
    identifiers = {document.record.document_id for document in documents}
    stale = [document.record.document_id for document in documents if document.record.status is DocumentStatus.SUPERSEDED]
    invalid = [
        document.record.document_id
        for document in documents
        if document.record.metadata.get("superseded_by") not in (None, *identifiers)
    ]
    for document in documents:
        by_hash.setdefault(document.record.content_sha256, []).append(document.record.document_id)
    return AuditReport(
        duplicate_document_ids=[ids for ids in by_hash.values() if len(ids) > 1],
        stale_document_ids=stale,
        invalid_supersession_ids=invalid,
    )
