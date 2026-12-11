# Phase 1 — Data & Governance

## What this phase delivers

Stage 1 turns Markdown policy files into governed, indexable chunks. It deliberately separates
the irreversible decisions (source auditing, version state, ACL labels, and chunk boundaries) from
the retrieval and answer-generation decisions in later stages.

## Source document contract

Every `data/sample_docs/*.md` file begins with front matter containing `document_id`,
`collection_id`, `title`, `allowed_roles`, `status`, and `version`. The loader calculates a
SHA-256 for the body. This hash is the future incremental-update key: Stage 3 will only reindex a
document when the content hash changes.

`pto-policy-2024-draft.md` is intentionally `superseded`; it is retained in the DynamoDB audit
manifest but never vector-indexed. The 2026 final policy is the active version.

## Governance flow

```text
Markdown → loader/hash → auditor → ACL tag inheritance → chunker
         → DynamoDB manifests/chunks → deterministic embeddings → Qdrant payloads
```

The auditor reports duplicate content-hash groups, superseded documents, and broken
`superseded_by` links. It reports rather than silently deletes: data governance needs an audit
trail before a destructive choice is made.

## ACL enforcement model

Each `ChunkRecord` inherits `collection_id` and `allowed_roles` from its source document.
`filter_accessible` is the tested domain predicate: a caller sees a chunk only when role sets
intersect, or when the chunk is explicitly `public`. Stage 2 will compile the same rule to a
Qdrant payload filter **before** vector candidates are retrieved; output filtering is insufficient
because it still exposes restricted content to the model.

## Chunking choices

| Strategy | Boundary | Best use | Trade-off |
| --- | --- | --- | --- |
| `fixed` | Word count with overlap | Baseline/diagnostics | Can split a table or rule from its heading |
| `structure_aware` | Markdown headings, then word window | Policies and runbooks | Small sections can produce uneven chunks |
| `sentence_window` | Sliding sentence windows | Narrative prose | Markdown tables have weak sentence boundaries |

The default is `structure_aware`. It prefixes the heading path into chunk text, preserving local
context such as `Paid Time Off Policy 2026 > Approval table`.

## Storage adapters

`DynamoManifestStore` writes the document manifest and chunk metadata to `rag_documents` and
`rag_chunks`. `QdrantChunkStore` creates an `acmecorp_chunks` collection with 64-dimensional
vectors and stores retrieval-ready payload metadata, including role lists. The Stage 1 embedding
adapter is deterministic and local, making tests reproducible. Stage 2 replaces it via the
`EmbeddingProvider` seam with Ollama `embeddinggemma`; no chunking or governance code changes.

## Run locally

Start and initialize infrastructure first:

```bash
cd infra
make up
make bootstrap-db
cd ..
```

Install the declared dependencies with `uv sync --group dev` if `uv` is available, then ingest:

```bash
python -m services.ingestion_governance.cli --chunker structure_aware
```

Choose `fixed` or `sentence_window` to compare boundaries. The CLI prints the active document and
chunk count, plus audit findings.

## Phase verification

```bash
.venv/bin/python -m pytest -q
uv run python -m services.ingestion_governance.cli --chunker structure_aware
```

The tests demonstrate ACL isolation, meaningful differences among all three chunkers, and stale
PTO draft detection. The CLI is the integration check against running DynamoDB Local and Qdrant.
