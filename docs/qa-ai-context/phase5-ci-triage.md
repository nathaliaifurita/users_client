# Phase 5 — CI triage (pytest)

**Job:** CI / test — `.github/workflows/ci.yml`  
**Steps:** Ruff → `npx allure run -- pytest` with coverage reports → GitHub Pages (`reports/<sha>/`) → Allure PR comment on pull requests.

**Allure:** PR summary comments and hosted HTML at `https://nathaliaifurita.github.io/users_client/reports/<commit-sha>/` (see [Allure GitHub Action](https://allurereport.org/docs/integrations-github-action/)).

## Symptoms

| Symptom | Often | Check |
|---------|-------|--------|
| `AssertionError` on status or JSON | Product/client change | Diff `client/users_client.py` |
| `requests.ConnectionError` | Infra / JSONPlaceholder down | Re-run; rely on mock tests |
| Coverage fail under 80% | New untested branches in `client/` | `pytest --cov-report=term-missing` |
| Ruff failure | Style on `client/` or `tests/` | `ruff check client tests` |

## Local repro

```bash
pytest -q
ruff check client tests
```

## LLM prompt (sanitized log only)

Context: users_client, pytest, job CI/test, branch @ SHA, changed paths, redacted log excerpt → clusters, classify flake|bug|infra|test, next 3 commands (`pytest ...`, `ruff ...`).

See [phase5-triage-record.md](./phase5-triage-record.md) for replay example.