# Repository tree (QA-relevant)

```text
users_client/
├── client/
│   ├── __init__.py
│   └── users_client.py          # APIClient — get_all_users, get_user_by_id
├── tests/
│   ├── conftest.py              # users_client, user_payload, users_client_unavailable
│   ├── test_users_client.py     # integration + unit (mock session)
│   ├── test_phase1_guardrails_smoke.py  # Phase 1 dry-run exemplar
│   ├── test_hitl_qa_docs_integrity.py  # pack inventory sync (optional gate)
│   ├── hitl_qa_docs_integrity.py      # helpers for integrity tests
│   └── fixtures/
│       └── users.json           # sample payload (user_payload fixture)
├── docs/
│   └── qa-ai-context/           # this pack
├── .cursor/rules/qa-ai-testing.mdc
├── copilot-instructions.md
├── .github/
│   ├── workflows/ci.yml
│   ├── workflows/pylint.yml
│   └── pull_request_template.md
├── pyproject.toml                 # pytest pythonpath, coverage fail_under=80
├── requirements.txt
└── README.md
```

## Config & CI

| Path | Role |
|------|------|
| `pyproject.toml` | `[tool.pytest.ini_options]`, `[tool.coverage.run]` omit `client/__init__.py` |
| `.github/workflows/ci.yml` | Python 3.12, Ruff, pytest + coverage artifacts |
| `tests/conftest.py` | `USERS_BASE_URL` constant for JSONPlaceholder |