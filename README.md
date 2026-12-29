# Users Client

![Coverage](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/nathaliaifurita/users_client/badges/coverage.json)

A small Python HTTP client for REST APIs that expose a `/users` resource. It wraps `requests` with a persistent session, JSON headers, an optional bearer token, and fixed request timeouts. The primary use case in this repository is calling [JSONPlaceholder](https://jsonplaceholder.typicode.com) for listing users and fetching a user by ID; the same client works against any compatible base URL.

The package also includes a small OpenAI Chat Completions client, a RAG helper that indexes caller-provided documents in Qdrant, retrieves similar texts, and answers with chat, a function-calling helper that lets the model trigger a users-API status lookup, an agent-like flow that summarizes retrieved docs and records the summary email in memory, and a FastAPI `POST /ask` server for the same RAG answer path. Consume the clients from your own Python code, run the included pytest suite, or start the API locally.

## Architecture & Tech Stack

| Component | Role |
|-----------|------|
| [`client/users_client.py`](client/users_client.py) | `APIClient` — `get_all_users()`, `get_user_by_id(user_id)` |
| [`client/openai_chat.py`](client/openai_chat.py) | `OpenAIChatClient` — `chat(messages)` and `complete(messages, tools=None)` using OpenAI Chat Completions |
| [`client/user_status.py`](client/user_status.py) | `get_user_status(email, users_client)` — active/inactive lookup by email |
| [`client/function_calling.py`](client/function_calling.py) | `ask_with_tools()` — run model tool calls, then return the final answer |
| [`client/openai_embeddings.py`](client/openai_embeddings.py) | `OpenAIEmbeddingsClient` — `embed(text)` using OpenAI Embeddings |
| [`client/qdrant_http.py`](client/qdrant_http.py) | `QdrantHttpClient` — collection ensure, upsert, and query against Qdrant REST |
| [`client/rag.py`](client/rag.py) | `RagClient` — `index(docs)`, `search(question)`, `ask(question)`; `build_prompt()` |
| [`client/mailer.py`](client/mailer.py) | `Mailer` — `send_email()` records messages in an in-memory outbox |
| [`client/agent_flow.py`](client/agent_flow.py) | `summarize_and_email()` — search, summarize, and record the summary email |
| [`client/rag_api.py`](client/rag_api.py) | FastAPI app — `POST /ask` searches, builds a prompt, and returns `{"answer": ...}` |
| [`client/openai_debug.py`](client/openai_debug.py) | Retry, tiktoken counts, and OpenAI request/response logging |
| [`tests/`](tests/) | Pytest integration and unit tests (live HTTP + mocks) |
| [`pyproject.toml`](pyproject.toml) | Pytest `pythonpath` and coverage settings |
| [`requirements.txt`](requirements.txt) | Runtime and dev dependencies |

**Stack:** Python 3, [`requests`](https://requests.readthedocs.io/), [`FastAPI`](https://fastapi.tiangolo.com/), [`Uvicorn`](https://www.uvicorn.org/), [`NumPy`](https://numpy.org/), [`TensorFlow`](https://www.tensorflow.org/), [`PyTorch`](https://pytorch.org/), [`scikit-learn`](https://scikit-learn.org/), [`pytest`](https://docs.pytest.org/), and [`pytest-cov`](https://pytest-cov.readthedocs.io/). NumPy and the machine-learning libraries are installed from `requirements.txt` but are not currently used by the HTTP client. Optional dev tools listed in requirements: `pylint`, `black` (no project config for these yet).

**Request flow:** Your code or tests instantiate `APIClient` → `requests.Session` issues `GET` to `{base_url}/users` or `{base_url}/users/{id}` with a 10-second timeout.

```text
users_client/
├── client/
│   ├── __init__.py
│   ├── agent_flow.py
│   ├── function_calling.py
│   ├── mailer.py
│   ├── openai_chat.py
│   ├── openai_debug.py
│   ├── openai_embeddings.py
│   ├── qdrant_http.py
│   ├── rag.py
│   ├── rag_api.py
│   ├── user_status.py
│   └── users_client.py
├── tests/
│   ├── conftest.py
│   ├── test_agent_flow.py
│   ├── test_function_calling.py
│   ├── test_mailer.py
│   ├── test_openai_chat.py
│   ├── test_openai_debug.py
│   ├── test_openai_embeddings.py
│   ├── test_qdrant_http.py
│   ├── test_rag.py
│   ├── test_rag_api.py
│   ├── test_user_status.py
│   ├── test_users_client.py
│   └── fixtures/
│       └── users.json       # sample payload (user_payload fixture; unused by current tests)
├── pyproject.toml
├── requirements.txt
├── .gitignore
└── README.md
```

## Prerequisites

- **Python 3** with `venv` and `pip` (local development uses 3.12; the repo does not pin a minimum version in config files).
- **Network access** when running the default tests—they call `https://jsonplaceholder.typicode.com` over the public internet.
- Docker and external databases are **not** required to run the pytest suite. Live RAG indexing and search need Qdrant listening on `http://localhost:6333`.

## Installation & Setup

```bash
git clone [TODO: repository clone URL]
cd users_client
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Confirm the virtualenv is active:

```bash
which python   # should resolve to .venv/bin/python
```

## Configuration

Library clients are configured via constructor arguments. The FastAPI server reads environment variables and the repo does not ship `.env.example`:

| Variable | Description | Default / Required |
|----------|-------------|-------------------|
| `OPENAI_API_KEY` | OpenAI API key used by the FastAPI RAG server | **Required** to start the API |
| `QDRANT_URL` | Qdrant base URL for `POST /ask` | Optional (`http://localhost:6333`) |

Constructor arguments for `APIClient`:

| Variable | Description | Default / Required |
|----------|-------------|-------------------|
| `base_url` | API root URL; trailing slashes are stripped internally | **Required** |
| `api_key` | When set, adds `Authorization: Bearer {api_key}` to the session | Optional (`None`) |

On construction, the session always sets `Content-Type: application/json` and `Accept: application/json`.

The OpenAI client takes its API key in the constructor and defaults to `gpt-4o-mini`. Pass `model=` to select a different OpenAI chat model. Keep API keys out of source control.

`RagClient` uses the same OpenAI API key, defaults to Qdrant at `http://localhost:6333`, collection `internal_docs`, embeddings model `text-embedding-3-small`, and chat model `gpt-4o-mini`.

## Usage

### Python

```python
from client.users_client import APIClient

client = APIClient("https://jsonplaceholder.typicode.com", api_key="test-key")

# List users — raises requests.HTTPError if status is not successful
users_response = client.get_all_users()
users = users_response.json()

# Single user — returns the raw Response; check status_code yourself
user_response = client.get_user_by_id(1)
if user_response.status_code == 200:
    user = user_response.json()
```

### OpenAI chat

```python
from client.openai_chat import OpenAIChatClient

chat_client = OpenAIChatClient(api_key="your-openai-api-key")
answer = chat_client.chat(
    [{"role": "user", "content": "Explain what this users API client does."}]
)
print(answer)
```

`chat()` accepts a non-empty list of chat messages and returns the assistant's text. `complete()` returns the full assistant message and can send `tools`. HTTP errors are raised with `requests`' standard exceptions. Chat and embeddings retry HTTP 429 and 5xx with exponential backoff, count tokens with `tiktoken`, and log inputs, outputs, and token counts. API keys are not logged.

### Function calling

```python
from client.function_calling import ask_with_tools
from client.openai_chat import OpenAIChatClient
from client.users_client import APIClient

chat_client = OpenAIChatClient(api_key="your-openai-api-key")
users_client = APIClient("https://jsonplaceholder.typicode.com")
print(ask_with_tools(chat_client, users_client, "Is user Sincere@april.biz active?"))
```

`ask_with_tools()` lets the model call `get_user_status(email)`. A matching users-API email is `active`; a missing email is `inactive`. The helper then sends the tool result back and returns the final assistant text. `chat()` is unchanged.

### RAG with Qdrant

Start Qdrant locally so it listens on port `6333`, then index documents and ask questions:

```python
from client.rag import RagClient

rag = RagClient(api_key="your-openai-api-key")
rag.index(
    [
        {"id": "1", "text": "Refund policy updated in May 2024"},
        {"id": "2", "text": "How to reset a user password"},
    ]
)
print(rag.search("refund policy"))
print(rag.ask("What changed in the refund policy?"))
```

`index()` embeds each `{id, text}` document and upserts it into Qdrant. If the collection already exists, its vector size must match the embedding size. `search()` returns the nearest payloads and logs the retrieved docs. `ask()` sends those texts to the chat client as context. `build_prompt(user_input, retrieved_docs)` combines retrieved hit texts with the user question, caps context by token count, and tells the model to answer only from that context. Pytest mocks Qdrant and OpenAI HTTP, so the suite does not need a running Qdrant instance.

To debug a prompt by hand, copy the logged prompt into the OpenAI Playground and compare answers. The app does not call Playground.

### Agent-like summarize and email

```python
from client.agent_flow import summarize_and_email
from client.mailer import Mailer
from client.openai_chat import OpenAIChatClient
from client.rag import RagClient

rag = RagClient(api_key="your-openai-api-key")
chat_client = OpenAIChatClient(api_key="your-openai-api-key")
mailer = Mailer()
print(
    summarize_and_email(
        "summarize recent docs and email me a summary",
        rag,
        chat_client,
        mailer,
    )
)
print(mailer.outbox)
```

`summarize_and_email()` searches Qdrant, builds the existing context prompt, asks chat for a summary, and records the email in `Mailer.outbox`. No real mail is sent. The default recipient is `me@example.com`.

### FastAPI RAG API

Set `OPENAI_API_KEY`, start Qdrant on port `6333` if you want live retrieval, then run:

```bash
export OPENAI_API_KEY=your-openai-api-key
python -m client.rag_api
```

Or:

```bash
uvicorn client.rag_api:app --port 8000
```

```bash
curl -s -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "What changed in the refund policy?"}'
```

`POST /ask` reads `question`, searches Qdrant, builds the existing context prompt, asks chat, and returns `{"answer": "..."}`. Missing or empty `question` returns HTTP 400.

**Behavior:**

- `get_all_users()` calls `response.raise_for_status()` before returning.
- `get_user_by_id(user_id)` does **not** call `raise_for_status()`; handle 404 and other statuses via `response.status_code`.

### Equivalent HTTP (what the client calls)

```bash
curl -s -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  "https://jsonplaceholder.typicode.com/users"

curl -s -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  "https://jsonplaceholder.typicode.com/users/1"
```

With an API key:

```bash
curl -s -H "Accept: application/json" \
  -H "Authorization: Bearer test-key" \
  "https://jsonplaceholder.typicode.com/users/1"
```

The FastAPI server can be started with `python -m client.rag_api` or `uvicorn client.rag_api:app --port 8000`. There is no packaged console script in this repository.

## Testing & Quality Checks

### Tests and coverage

From the project root with the virtualenv activated:

```bash
pytest
```

[`pyproject.toml`](pyproject.toml) configures pytest with:

- `pythonpath = ["."]`
- `--cov=client --cov-branch --cov-report=term-missing`
- Coverage `fail_under = 80` for the `client` package (`client/__init__.py` omitted)

CI runs the same suite and publishes coverage reports:

- XML: `coverage.xml`
- HTML: `htmlcov/`

Download the `pytest-coverage` artifact from the GitHub Actions CI run.

To generate the same reports locally:

```bash
pytest --cov-report=xml:coverage.xml --cov-report=html:htmlcov
```

Open `htmlcov/index.html` to inspect line and branch coverage. Coverage must stay at or above 80% for the `client` package.

The suite includes live integration tests against JSONPlaceholder, parametric invalid-ID cases (404), mocked `500`/`503` responses, mocked OpenAI/Qdrant HTTP for chat, embeddings, RAG, function calling, the summarize-and-email flow, FastAPI `/ask`, retries, and token logging, and an assertion that `api_key` sets the `Authorization` header.

### Linters and formatters

`pylint` and `black` are install dependencies but are not wired in CI or config files in this repo. You can run them manually:

```bash
pylint client tests
black --check client tests
```

[TODO: add pylint/black configuration or documented Makefile/CI targets if the team standardizes on them.]

## License & deployment

- **License:** [TODO: add LICENSE file and document SPDX identifier here.]
- **Deployment:** Library-only; no container or hosting target defined in this repository.