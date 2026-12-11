"""Create the local DynamoDB tables used by later stages; safe to run repeatedly."""

from __future__ import annotations

import os
import time

import boto3
from botocore.exceptions import BotoCoreError, ClientError

ENDPOINT_URL = os.getenv("DYNAMODB_ENDPOINT_URL", "http://localhost:8000")
REGION = os.getenv("AWS_REGION", "us-east-1")

TABLES = (
    ("rag_documents", "document_id", None),
    ("rag_chunks", "document_id", "chunk_id"),
    ("rag_acl_rules", "collection_id", "role"),
    ("rag_feedback", "event_id", None),
)


def table_definition(name: str, partition_key: str, sort_key: str | None) -> dict:
    attributes = [{"AttributeName": partition_key, "AttributeType": "S"}]
    key_schema = [{"AttributeName": partition_key, "KeyType": "HASH"}]
    if sort_key:
        attributes.append({"AttributeName": sort_key, "AttributeType": "S"})
        key_schema.append({"AttributeName": sort_key, "KeyType": "RANGE"})
    return {
        "TableName": name,
        "AttributeDefinitions": attributes,
        "KeySchema": key_schema,
        "BillingMode": "PAY_PER_REQUEST",
    }


def main() -> None:
    dynamodb = boto3.client(
        "dynamodb",
        endpoint_url=ENDPOINT_URL,
        region_name=REGION,
        aws_access_key_id="local",
        aws_secret_access_key="local",
    )
    for attempt in range(20):
        try:
            existing = set(dynamodb.list_tables()["TableNames"])
            break
        except BotoCoreError:
            if attempt == 19:
                raise
            time.sleep(1)
    for name, partition_key, sort_key in TABLES:
        if name in existing:
            print(f"exists: {name}")
            continue
        try:
            dynamodb.create_table(**table_definition(name, partition_key, sort_key))
            print(f"created: {name}")
        except ClientError as error:
            if error.response["Error"]["Code"] != "ResourceInUseException":
                raise
            print(f"exists: {name}")


if __name__ == "__main__":
    main()
