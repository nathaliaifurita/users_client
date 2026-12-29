---
name: "GPT debug reliability"
overview: "Add OpenAI retry/backoff, request logging, and tiktoken counts, then fix embedding-size mismatches, tighten RAG prompts, and cap retrieved context by token count."
todos:
  - id: "add-debug-deps"
    content: "Add tenacity and tiktoken to requirements.txt"
    status: pending
  - id: "retry-log-tokens"
    content: "Add retry, logging, and tiktoken counts to OpenAI chat and embeddings"
    status: pending
  - id: "rag-prompt-cap"
    content: "Tighten build_prompt(), cap context tokens, and log retrieved docs"
    status: pending
  - id: "collection-size-check"
    content: "Reject existing Qdrant collections whose vector size does not match"
    status: pending
  - id: "debug-tests-readme"
    content: "Add mocked tests and document retries, logging, and Playground checks"
    status: pending
isProject: false
---

# Debug and harden GPT/RAG calls

## Goal

Make the existing OpenAI/RAG path easier to debug and less flaky: retry rate limits, log each call, count tokens, reject embedding-size mismatches, tighten prompts, and cap retrieved context.

## Decisions

- Keep `requests`. Do not add the OpenAI SDK.
- Add `tenacity` and `tiktoken` to [`requirements.txt`](requirements.txt). Pin versions that still install on Pylint CI Pythons 3.8–3.10 if needed.
- Retry OpenAI chat and embeddings on HTTP 429 and 5xx with exponential backoff. Do not retry 401/400.
- Log prompt or embedding input, retrieved docs, model response, and token counts. Never log API keys.
- Keep whole-document indexing. Cap retrieved context in [`build_prompt()`](client/rag.py) by token count.
- Tighten `build_prompt()` so the model must answer only from the provided context.
- [`QdrantHttpClient.ensure_collection()`](client/qdrant_http.py) must reject an existing collection whose vector size does not match.
- Document Playground as a manual prompt-check step. Do not call Playground from code.

## Implementation

### New [`client/openai_debug.py`](client/openai_debug.py)

- `count_tokens(text, model)` using `tiktoken`.
- `log_openai_call(...)` for input, output, and token counts.
- Shared retry helper for OpenAI HTTP 429/5xx.

### [`client/openai_chat.py`](client/openai_chat.py) and [`client/openai_embeddings.py`](client/openai_embeddings.py)

- Wrap the HTTP POST with retry/backoff.
- Count tokens and log request/response after a successful call.
- Keep current return values so RAG, function calling, and `/ask` stay unchanged.

### [`client/rag.py`](client/rag.py)

- Tighten `build_prompt()` with an instruction to answer only from Context and say when the docs do not contain the answer.
- Cap joined retrieved texts to a fixed token budget before inserting them into the prompt.
- Log retrieved docs on `search()`.

### [`client/qdrant_http.py`](client/qdrant_http.py)

- When the collection already exists, read `result.config.params.vectors.size`.
- Raise `ValueError` if that size differs from the requested `vector_size`.

## Tests

Mock OpenAI/Qdrant HTTP, same style as existing client tests:

- Retry succeeds after a 429, and does not retry 401.
- Token counting and log records include input/output and omit the API key.
- `build_prompt()` includes the tighter instruction and truncates over-budget context.
- `ensure_collection()` raises on vector-size mismatch and still creates on 404.
- Existing chat, embeddings, RAG, and API tests still pass.

No live OpenAI or Qdrant in pytest.

## Docs

Update [`README.md`](README.md): retries, logging, token counts, context cap, collection-size check, and the manual Playground check.

## Verify

1. `ruff check client tests`
2. `pytest`
3. Coverage for `client` stays at or above 80%
