---
name: "FastAPI RAG ask"
overview: "Add a small FastAPI POST /ask server that searches Qdrant, builds the existing context prompt, asks chat, and returns {answer}, with config from environment variables."
todos:
  - id: "add-fastapi-deps"
    content: "Add fastapi, uvicorn, and httpx to requirements.txt"
    status: completed
  - id: "rag-api-app"
    content: "Add client/rag_api.py with POST /ask using search, build_prompt, and chat"
    status: completed
  - id: "rag-api-tests"
    content: "Add TestClient tests for /ask success, validation, and missing API key"
    status: completed
  - id: "readme-rag-api"
    content: "Document env vars, run command, and POST /ask in the README"
    status: completed
isProject: false
---

# FastAPI RAG `/ask` endpoint

## Goal

Expose the existing RAG helpers as a small HTTP API. `POST /ask` follows the snippet: search, `build_prompt()`, chat, return `{"answer": answer}`.

## Decisions

- Reuse [`RagClient.search()`](client/rag.py), [`build_prompt()`](client/rag.py), and [`OpenAIChatClient.chat()`](client/openai_chat.py).
- Do not change `RagClient.ask()`.
- Read `OPENAI_API_KEY` from the environment. Optional `QDRANT_URL`, default `http://localhost:6333`.
- Add `fastapi`, `uvicorn`, and `httpx` to [`requirements.txt`](requirements.txt). Pin versions that still install on the Pylint CI Pythons if needed.
- Put the app in [`client/rag_api.py`](client/rag_api.py) so existing `--cov=client` still covers it.
- CI stays Docker-free: tests mock search and chat. No live OpenAI or Qdrant in pytest.

## Implementation

### [`client/rag_api.py`](client/rag_api.py)

- Create `app = FastAPI()`.
- Build `RagClient` and `OpenAIChatClient` from env at startup. Missing `OPENAI_API_KEY` raises `ValueError`.
- `POST /ask`:
  - Read JSON `question`.
  - Reject missing or empty `question` with HTTP 400.
  - `docs = rag.search(question)`
  - `prompt = build_prompt(question, docs)`
  - `answer = chat_client.chat([{"role": "user", "content": prompt}])`
  - Return `{"answer": answer}`
- `if __name__ == "__main__": uvicorn.run(app, port=8000)`

Keep the handler small. Clients stay injectable for tests.

## Tests

Add [`tests/test_rag_api.py`](tests/test_rag_api.py) with FastAPI `TestClient`:

- Valid `question` returns `{"answer": ...}` and calls search, `build_prompt`, and chat in order.
- Missing or empty `question` returns 400.
- Startup without `OPENAI_API_KEY` fails.

Mock `RagClient.search` and `OpenAIChatClient.chat`. No live services.

## Docs and CI

- Update [`README.md`](README.md): FastAPI is now a server entry point; document env vars, `uvicorn`/`python -m` run command, and `POST /ask`.
- [`ruff check client tests`](.github/workflows/ci.yml) already covers the new module.
- Pylint still runs `git ls-files '*.py'`.

## Verify

1. `ruff check client tests`
2. `pytest`
3. Coverage for `client` stays at or above 80%
