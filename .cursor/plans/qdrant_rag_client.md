---
name: "Qdrant RAG client"
overview: "Add a requests-based RAG path to this repo: embed caller-provided docs, index and search Qdrant at localhost:6333, then send retrieved context through the existing OpenAI chat client."
todos:
  - id: "embeddings-client"
    content: "Add OpenAIEmbeddingsClient using requests against /v1/embeddings"
    status: completed
  - id: "qdrant-http-client"
    content: "Add QdrantHttpClient for collection ensure, upsert, and query against localhost:6333"
    status: completed
  - id: "rag-client"
    content: "Add RagClient.index/search/ask that retrieves Qdrant context then calls OpenAIChatClient"
    status: completed
  - id: "rag-tests"
    content: "Add mocked pytest coverage for embeddings, Qdrant HTTP, and RAG"
    status: completed
  - id: "readme-rag"
    content: "Document RAG usage and localhost Qdrant in README"
    status: completed
isProject: false
---

# Qdrant + OpenAI RAG in users_client

## Goal

Index caller-provided documents (`id` + `text`), retrieve the closest matches from Qdrant, and answer with [`OpenAIChatClient`](client/openai_chat.py) using that context.

Match the existing client style: `requests.Session`, constructor config, `raise_for_status()`, mocked HTTP tests. No `qdrant-client`, `openai` SDK, or `tiktoken`.

## Decisions already made

- Qdrant runs at `http://localhost:6333` (you start it separately).
- Tests mock Qdrant and OpenAI HTTP so CI stays Docker-free.
- Documents come from the caller, same shape as the snippet.
- Chat stays on the current default model `gpt-4o-mini` unless the caller overrides it.

## Architecture

```mermaid
flowchart LR
  docs["Caller docs id plus text"] --> ragIndex["RagClient.index"]
  ragIndex --> embed["OpenAIEmbeddingsClient"]
  embed --> qdrantUpsert["QdrantHttpClient upsert"]
  question["User question"] --> ragAsk["RagClient.ask"]
  ragAsk --> embed
  embed --> qdrantQuery["QdrantHttpClient query"]
  qdrantQuery --> chat["OpenAIChatClient"]
```

## New clients

### [`client/openai_embeddings.py`](client/openai_embeddings.py)

- `OpenAIEmbeddingsClient(api_key, model="text-embedding-3-small")`
- `POST https://api.openai.com/v1/embeddings` with Bearer auth, same session/header pattern as [`client/openai_chat.py`](client/openai_chat.py)
- `embed(text)` returns `data[0].embedding`
- Reject empty `api_key` and empty `text`
- Default vector size: 1536

### [`client/qdrant_http.py`](client/qdrant_http.py)

Name avoids clashing with the official `qdrant_client` package.

- `QdrantHttpClient(base_url="http://localhost:6333")`
- `ensure_collection(name, vector_size)`: `GET /collections/{name}`; on 404, `PUT /collections/{name}` with `{"vectors": {"size": vector_size, "distance": "Cosine"}}`
- `upsert(name, points)`: `PUT /collections/{name}/points?wait=true`
- `query(name, vector, limit=3)`: `POST /collections/{name}/points/query` with `query`, `limit`, `with_payload: true`; return payload texts/scores

Qdrant point IDs must be unsigned integers or UUIDs. Convert numeric string ids like `"1"` to ints; keep UUID strings; store original `id` and `text` in the payload.

### [`client/rag.py`](client/rag.py)

- `RagClient(api_key, qdrant_url="http://localhost:6333", collection_name="internal_docs", chat_model="gpt-4o-mini")`
- `index(docs)`: validate non-empty list of `{id, text}`, embed each text, ensure collection, upsert
- `search(question, limit=3)`: embed question, query Qdrant, return matching payloads
- `ask(question, limit=3)`: search, then call `OpenAIChatClient.chat()` with a system message that includes retrieved texts and the user question

Leave [`OpenAIChatClient`](client/openai_chat.py) unchanged.

## Tests

Add mocked unit tests, same style as [`tests/test_openai_chat.py`](tests/test_openai_chat.py):

- [`tests/test_openai_embeddings.py`](tests/test_openai_embeddings.py): auth headers, embed request/response, missing key/text, HTTP errors
- [`tests/test_qdrant_http.py`](tests/test_qdrant_http.py): create-on-404, skip create when collection exists, upsert body, query body, HTTP errors
- [`tests/test_rag.py`](tests/test_rag.py): index upserts payloads, search returns docs, ask injects retrieved context into chat messages, invalid docs/question

No live Qdrant or OpenAI calls in pytest.

## Docs and deps

- Update [`README.md`](README.md): new modules, RAG usage, Qdrant on `localhost:6333` for live use. Tests still do not need Docker.
- [`requirements.txt`](requirements.txt): no new packages.
- Coverage stays at or above 80% for `client`.

## Out of scope

- Docker Compose / starting Qdrant
- Indexing users from the users API
- Vendor SDKs from the original snippet
- Changing the existing chat or users clients

## Verify

1. `ruff check client tests`
2. `pytest` with mocked Qdrant/OpenAI HTTP
3. Coverage for `client` remains >= 80%
