# Phase 0 — Repo baseline (users_client)

**Purpose:** Paste this section into AI sessions in under 2 minutes. Multi-repo framework row: Cursor Project Library `docs/qa-ai/phase0-baseline.md` (not in this repository).

**Last updated:** 2026-12-29

---

## Quick paste block

```text
Repo: users_client — JSONPlaceholder HTTP client (Python 3, requests).
Tests: pytest in tests/; live GET integration + unittest.mock on session.
CI: .github/workflows/ci.yml — Ruff, pytest --cov=client (≥80%), Ubuntu 3.12.
Fixtures: tests/conftest.py (users_client, users_client_unavailable, user_payload).
Golden test: tests/test_users_client.py — test_get_user_invalid_ids, test_get_all_users_raises_when_request_fails.
No E2E UI. No secrets in prompts. Reuse conftest + patch.object(session, "get").
```

---

## Inventory

| Field | Value |
|-------|--------|
| **Domain** | Thin REST client for `/users` collection and `/users/{id}` |
| **Runtime** | Python 3 (CI 3.12) |
| **Test runners** | Pytest, pytest-cov |
| **API under test** | https://jsonplaceholder.typicode.com (public, read-only) |
| **E2E** | none |
| **Collections** | README curl examples; no Newman |

---

## CI touchpoints

| Job | Path | When |
|-----|------|------|
| CI / test | `.github/workflows/ci.yml` | push `main`, all PRs |
| Pylint (optional) | `.github/workflows/pylint.yml` | separate workflow |

**Merge criteria:** CI `test` job green; Phase 4 audit lines on test PRs per template.

---

## Flake risks (this repo)

| Risk | Mitigation |
|------|------------|
| JSONPlaceholder outage / rate limit | Mock tests cover contract; live tests may skip in fork only with human approval |
| Network latency | Existing `< 2.0` s assert on live calls—avoid adding more timing asserts |
| Shared session mutation | One `APIClient` per fixture invocation |

---

## Secrets policy

- Constructor `api_key` is optional Bearer header—use literals like `test-key` only.
- Never commit real tokens; no env-based secrets in this repo today.

---

## Golden exemplar paths (real, on disk)

| Layer | Path | Why |
|-------|------|-----|
| Live integration + 404 matrix | `tests/test_users_client.py` — `test_get_user_invalid_ids` | Parametrized status/body |
| Mock + `raise_for_status` | `tests/test_users_client.py` — `test_get_all_users_raises_when_request_fails` | HTTPError path |
| Fixture pattern | `tests/conftest.py` — `users_client_unavailable` | `patch.object` on session |

---

## Phase 0 verification checklist

- [x] Repo row documented (this file + Library `phase0-baseline.md`)
- [x] CI workflow path filled
- [x] Golden test paths linked
- [ ] Team Security sign-off on LLM policy (org-wide — Library placeholder)
- [ ] Flake hotspot after one week CI (optional)