from __future__ import annotations

import argparse
import os
from pathlib import Path

from .chunkers import get_chunker
from .pipeline import IngestionPipeline
from .stores import DynamoManifestStore, QdrantChunkStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest and govern AcmeCorp Markdown documents.")
    parser.add_argument("--source-dir", type=Path, default=Path("data/sample_docs"))
    parser.add_argument("--chunker", choices=("fixed", "structure_aware", "sentence_window"), default="structure_aware")
    parser.add_argument("--dynamodb-url", default=os.getenv("DYNAMODB_ENDPOINT_URL", "http://localhost:8000"))
    parser.add_argument("--qdrant-url", default=os.getenv("QDRANT_URL", "http://localhost:6333"))
    args = parser.parse_args()
    pipeline = IngestionPipeline(get_chunker(args.chunker), DynamoManifestStore(args.dynamodb_url), QdrantChunkStore(args.qdrant_url))
    summary = pipeline.run(args.source_dir)
    print(f"Indexed {summary.documents_indexed} active documents and {summary.chunks_indexed} chunks using {args.chunker}.")
    print(f"Superseded: {', '.join(summary.audit.stale_document_ids) or 'none'}")
    print(f"Duplicate groups: {summary.audit.duplicate_document_ids or 'none'}")


if __name__ == "__main__":
    main()
