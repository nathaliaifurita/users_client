---
name: "Context-aware prompt"
overview: "Add a tested build_prompt() helper that combines retrieved Qdrant hits with the user question, without changing RagClient.ask()."
todos:
  - id: "implement-build-prompt"
    content: "Add build_prompt() in client/rag.py with safe payload text extraction and fallback"
    status: completed
  - id: "prompt-tests"
    content: "Add unit tests for build_prompt() without changing ask() tests"
    status: completed
  - id: "readme-note"
    content: "Document build_prompt() in the README RAG section"
    status: completed
isProject: false
---

# Context-aware prompt helper

## Goal

Add a standalone, easy-to-test prompt builder that turns retrieved Qdrant hits and the user question into one context-aware prompt string. Keep [`RagClient.ask()`](client/rag.py) on its current system + user chat messages.

## Implementation

Add `build_prompt(user_input, retrieved_docs)` in [`client/rag.py`](client/rag.py).

Prompt text follows the requested template:

```python
You're an expert assistant trained on internal company documents.

Context:
{doc_text}

Question:
{user_input}

Answer in a clear, concise manner.
```

Document extraction keeps the current `ask()` safety rules, because `search()` returns scored points and some hits may lack text:

- Read `payload.text` with `.get()`, same as `ask()`.
- Skip hits with missing or empty text.
- Join remaining texts with `"\n\n"`.
- If no usable text remains, set context to `"No documents found."`.

Do not change `index()`, `search()`, or `ask()`. Do not call `build_prompt()` from `ask()`.

## Tests

Add unit tests in [`tests/test_rag.py`](tests/test_rag.py):

- Two hits with payload text produce the full prompt, joined by a blank line.
- Hits without payload text are skipped.
- Empty retrieval uses `"No documents found."` in the Context section.
- The user question appears under `Question:`.

Existing `ask()` tests stay as they are.

## Docs

Add a short README note under the RAG section that `build_prompt()` is available for callers who want the combined prompt string. Leave the `ask()` usage sample unchanged.

## Verify

1. `ruff check client tests`
2. `pytest`
3. Coverage for `client` stays at or above 80%
