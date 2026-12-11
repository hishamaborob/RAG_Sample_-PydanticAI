"""Markdown loading with deliberately small, dependency-free front matter parsing."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from packages.contracts import AccessRole, DocumentRecord, DocumentStatus


@dataclass(frozen=True)
class LoadedDocument:
    record: DocumentRecord
    body: str
    path: Path


def _values(value: str) -> list[str]:
    return [item.strip().strip('"\'') for item in value.strip().strip("[]").split(",") if item.strip()]


def parse_markdown(path: Path, collection_default: str = "acmecorp-knowledge") -> LoadedDocument:
    raw = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", raw, re.DOTALL)
    if not match:
        raise ValueError(f"{path}: expected YAML-style front matter")
    metadata = {
        key.strip(): value.strip()
        for line in match.group(1).splitlines()
        if ":" in line
        for key, value in [line.split(":", 1)]
    }
    required = {"document_id", "title", "allowed_roles", "status", "version"}
    missing = required - metadata.keys()
    if missing:
        raise ValueError(f"{path}: missing front matter fields: {', '.join(sorted(missing))}")
    body = match.group(2).strip()
    roles = {AccessRole(role) for role in _values(metadata["allowed_roles"])}
    superseded_by = metadata.get("superseded_by")
    record = DocumentRecord(
        document_id=metadata["document_id"],
        collection_id=metadata.get("collection_id", collection_default),
        title=metadata["title"],
        source_uri=str(path),
        content_sha256=hashlib.sha256(body.encode()).hexdigest(),
        allowed_roles=roles,
        status=DocumentStatus(metadata["status"]),
        version=metadata["version"],
        supersedes_document_id=None,
        metadata={"superseded_by": superseded_by} if superseded_by else {},
    )
    return LoadedDocument(record=record, body=body, path=path)


def load_corpus(directory: Path) -> list[LoadedDocument]:
    return [parse_markdown(path) for path in sorted(directory.glob("*.md"))]
