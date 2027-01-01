# Users Client

![Coverage](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/nathaliaifurita/users_client/badges/coverage.json)

A small Python HTTP client for REST APIs that expose a `/users` resource. It wraps `requests` with a persistent session, JSON headers, an optional bearer token, and fixed request timeouts. The primary use case in this repository is calling [JSONPlaceholder](https://jsonplaceholder.typicode.com) for listing users and fetching a user by ID; the same client works against any compatible base URL.

There is no CLI or standalone server in this repo—consume `APIClient` from your own Python code or run the included pytest suite.

**AI-assisted QA (HITL):** guardrails in `.cursor/rules/qa-ai-testing.mdc`; context pack and Phase 0 baseline in [`docs/qa-ai-context/`](docs/qa-ai-context/README.md).

## Architecture & Tech Stack

| Component | Role |
|-----------|------|
| [`client/users_client.py`](client/users_client.py) | `APIClient` — `get_all_users()`, `get_user_by_id(user_id)` |
| [`tests/`](tests/) | Pytest integration and unit tests (live HTTP + mocks) |
| [`pyproject.toml`](pyproject.toml) | Pytest `pythonpath` and coverage settings |
| [`requirements.txt`](requirements.txt) | Runtime and dev dependencies |

**Stack:** Python 3, [`requests`](https://requests.readthedocs.io/), [`pytest`](https://docs.pytest.org/), and [`pytest-cov`](https://pytest-cov.readthedocs.io/). Optional dev tools listed in requirements: `pylint`, `black` (no project config for these yet).

**Request flow:** Your code or tests instantiate `APIClient` → `requests.Session` issues `GET` to `{base_url}/users` or `{base_url}/users/{id}` with a 10-second timeout.

```text
users_client/
├── client/
│   ├── __init__.py
│   └── users_client.py
├── tests/
│   ├── conftest.py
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
- Docker and external databases are **not** required.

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

This project does not read environment variables or ship `.env.example`. Configure the client via constructor arguments:

| Variable | Description | Default / Required |
|----------|-------------|-------------------|
| `base_url` | API root URL; trailing slashes are stripped internally | **Required** |
| `api_key` | When set, adds `Authorization: Bearer {api_key}` to the session | Optional (`None`) |

On construction, the session always sets `Content-Type: application/json` and `Accept: application/json`.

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

There is no `main.py`, `python -m` entry point, or packaged console script in this repository.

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

### CI HTML reports (pytest, pip only)

CI runs `pytest` with `pytest-html` and `pytest-cov` (no Node/npm). Reports are published to **GitHub Pages** under:

`https://nathaliaifurita.github.io/users_client/reports/<commit-sha>/`

(`index.html` = pytest HTML report; `coverage/` = HTML coverage for that run.)

On **pull requests**, CI posts a **Pytest results** summary comment from JUnit XML (`publish-unit-test-result-action`).

**One-time setup:** In the repository **Settings → Pages**, set the source to the **`gh-pages`** branch and the **`/ (root)`** folder (CI pushes reports into `reports/<sha>/` on that branch).

To generate the same reports locally:

```bash
pytest --junitxml=pytest-results.xml --html=pytest-report.html --self-contained-html \
  --cov-report=xml:coverage.xml --cov-report=html:htmlcov
```

Open `htmlcov/index.html` to inspect line and branch coverage. Coverage must stay at or above 80% for the `client` package.

The suite includes live integration tests against JSONPlaceholder, parametric invalid-ID cases (404), mocked `500`/`503` responses, and an assertion that `api_key` sets the `Authorization` header.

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