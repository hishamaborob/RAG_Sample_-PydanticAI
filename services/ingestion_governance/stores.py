"""Concrete Stage 1 persistence adapters; business logic remains storage-agnostic."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import NAMESPACE_URL, uuid5

from packages.contracts import ChunkRecord, DocumentRecord

class DynamoManifestStore:
    def __init__(self, endpoint_url: str, region_name: str = "us-east-1") -> None:
        import boto3

        self.resource = boto3.resource("dynamodb", endpoint_url=endpoint_url, region_name=region_name, aws_access_key_id="local", aws_secret_access_key="local")

    def upsert_document(self, document: DocumentRecord) -> None:
        item = document.model_dump(mode="json")
        item["allowed_roles"] = sorted(item["allowed_roles"])
        self.resource.Table("rag_documents").put_item(Item=item)

    def upsert_chunks(self, chunks: Sequence[ChunkRecord]) -> None:
        table = self.resource.Table("rag_chunks")
        with table.batch_writer() as batch:
            for chunk in chunks:
                item = chunk.model_dump(mode="json")
                item["allowed_roles"] = sorted(item["allowed_roles"])
                batch.put_item(Item=item)


class QdrantChunkStore:
    def __init__(self, url: str, collection: str = "acmecorp_chunks", vector_size: int = 64) -> None:
        from qdrant_client import QdrantClient
        from qdrant_client.models import Distance, VectorParams

        # The project pins the local server independently from the Python SDK. Basic
        # collection/upsert APIs used in Stage 1 are compatible across these versions.
        self.client, self.collection = QdrantClient(url=url, check_compatibility=False), collection
        if not self.client.collection_exists(collection):
            self.client.create_collection(collection, vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE))

    def upsert(self, chunks: Sequence[ChunkRecord], vectors: Sequence[Sequence[float]]) -> None:
        from qdrant_client.models import PointStruct

        points = []
        for chunk, vector in zip(chunks, vectors, strict=True):
            payload = chunk.model_dump(mode="json")
            payload["allowed_roles"] = sorted(payload["allowed_roles"])
            points.append(PointStruct(id=str(uuid5(NAMESPACE_URL, chunk.chunk_id)), vector=list(vector), payload=payload))
        self.client.upsert(collection_name=self.collection, points=points, wait=True)
