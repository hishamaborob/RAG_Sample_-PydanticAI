# Architecture — Stage 0

## Purpose and operating mode

This project demonstrates a production-shaped RAG system for the fictional **AcmeCorp Policies
& Runbooks** knowledge base. Local development defaults to Ollama (`qwen3:8b` for generation and
`embeddinggemma` for embeddings). A deterministic provider will later keep tests runnable when
Ollama is unavailable. No service may depend directly on a concrete model or database client.

## Component boundaries

```text
Markdown corpus
  │
  ▼
Ingestion & governance ───────────────► DynamoDB Local
  │                                      manifests, hashes, ACL rules, feedback
  ▼
Qdrant ── vectors + chunk payloads
  │
  ▼
MCP retrieval server ── ACL-filtered hybrid retrieval, reranking
  │
  ▼
FastAPI / PydanticAI orchestrator ── guardrails, structured answer, traces
  │                                      │
  ▼                                      ├── Prometheus ──► Grafana
React client                             └── Langfuse (optional)
```

The PydanticAI agent invokes only MCP tools. It never imports a Qdrant or DynamoDB implementation.
The MCP server receives an `AccessContext` and applies the role filter in the vector query before
candidate chunks are returned. Generation therefore cannot use unauthorised context.

## Shared contracts

`packages/contracts/models.py` holds Pydantic v2 data contracts. `protocols.py` defines the
repository/provider seams: document persistence, vector persistence, embeddings, reranking, and
completion. Later services depend on these abstractions rather than each other’s internals.

Key invariants:

1. Every document and chunk carries at least one allowed role.
2. A document content SHA-256 identifies the exact version indexed.
3. A chunk inherits its document's collection and allowed roles.
4. Retrieval requests always include caller access context.
5. Citations identify a chunk and source document, not merely a generated URL.

## Data layout

DynamoDB Local exposes four tables:

| Table | Keys | Responsibility |
| --- | --- | --- |
| `rag_documents` | `document_id` | manifest, version, hash, lifecycle status |
| `rag_chunks` | `document_id`, `chunk_id` | chunk metadata and audit trail |
| `rag_acl_rules` | `collection_id`, `role` | collection-to-role policy |
| `rag_feedback` | `event_id` | user helpfulness events |

Qdrant becomes the online retrieval index. Its payload will duplicate only retrieval-required
metadata: chunk/document IDs, collection, role list, heading path, and source metadata. This
permits server-side ACL filtering without a DynamoDB round-trip in the hot path.

## Local topology

`infra/docker-compose.yml` starts DynamoDB Local on `8000`, Qdrant on `6333`, Prometheus on
`9090`, and Grafana on `3000`. Prometheus is preconfigured to scrape a future RAG API `/metrics`
endpoint. The default `.env.example` targets an Ollama daemon on the host; model calls do not
require an external API key.

Start infrastructure and initialize tables:

```bash
cd infra
make up
make bootstrap-db
```

## Security and observability decisions

ACL is enforced before retrieval, not by post-processing generated answers. The sample corpus
contains HR, finance, engineering, and public documents specifically to test this boundary.

Observability remains optional during local-only operation. Later stages will emit structured
stage timings, Prometheus metrics, OpenTelemetry spans, and (when configured) Langfuse traces.
The initial Grafana dashboard is intentionally empty; Stage 4 owns its operational panels.

## Stage ownership

Stage 0 creates contracts and infrastructure only. Stage 1 owns ingestion/governance; Stage 2
owns retrieval, MCP, and answer generation; Stages 3–4 own evaluation/operations; Stage 5 owns
the web client. This prevents premature coupling between components.
