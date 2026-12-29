---
name: "Live RAG verification"
overview: "Start Qdrant on localhost:6333 with Docker, wait for the user to export OPENAI_API_KEY, then run the README RagClient sample for index(), search(), and ask()."
todos:
  - id: "start-docker-qdrant"
    content: "Start Docker Desktop if needed, run Qdrant on localhost:6333, and confirm readiness"
    status: completed
  - id: "run-live-rag-sample"
    content: "After OPENAI_API_KEY is exported, run README index/search/ask and verify the refund-policy result"
    status: in_progress
isProject: false
---

# Live RAG check with Qdrant and OpenAI

## Goal

Finish the remaining PR test-plan item: run [`RagClient`](client/rag.py) `index()`, `search()`, and `ask()` against the README sample docs, using real Qdrant on `localhost:6333` and a real OpenAI key.

No code changes.

## Current blockers

- Qdrant is not listening on port 6333.
- Docker CLI is installed, but the Docker daemon is not reachable (`docker info` failed). Docker Desktop likely needs to be started.
- `OPENAI_API_KEY` is unset. You will export it; the key must not be pasted into chat or written into repo files.

## Steps

1. Start Docker Desktop if needed (`open -a Docker`), then wait until `docker info` succeeds.
2. Start Qdrant:
   - If a container already publishes 6333, reuse it.
   - Otherwise run the official image, for example `qdrant/qdrant`, mapping `6333:6333`.
   - Confirm `GET http://localhost:6333/readyz` succeeds.
3. Confirm `OPENAI_API_KEY` is set in the environment without printing the value.
4. Activate `.venv` and run the README sample from the repo root, reading the key from the environment:

```python
from client.rag import RagClient
import os

rag = RagClient(api_key=os.environ["OPENAI_API_KEY"])
rag.index(
    [
        {"id": "1", "text": "Refund policy updated in May 2024"},
        {"id": "2", "text": "How to reset a user password"},
    ]
)
print(rag.search("refund policy"))
print(rag.ask("What changed in the refund policy?"))
```

5. Success criteria:
   - `index()` completes without HTTP errors.
   - `search("refund policy")` returns the refund-policy document among the hits.
   - `ask("What changed in the refund policy?")` returns non-empty assistant text grounded in that document.

## Out of scope

- Code or README edits
- Committing the API key
- Stopping or deleting the Qdrant container unless you ask
