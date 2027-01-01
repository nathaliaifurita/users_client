# Phase 1 verification (guardrails + context pack)

**Plan:** Human-in-the-Loop AI-Accelerated QA — Phase 1  
**Repo:** [users_client](https://github.com/nathaliaifurita/users_client)  
**Baseline:** `main` @ [PR #19](https://github.com/nathaliaifurita/users_client/pull/19) merge  
**Date:** 2026-12-29

## 1.1 Repo rules — done

| Item | Location |
|------|----------|
| Cursor guardrails | `.cursor/rules/qa-ai-testing.mdc` |
| Copilot pointer | `copilot-instructions.md` |

## 1.2 Context bundle — done

| Item | Location |
|------|----------|
| Index + paste order | [README.md](./README.md) |
| Layout | [repo-tree.md](./repo-tree.md) |
| Exemplars | [exemplar-test.md](./exemplar-test.md) |
| HTTP contract | [api-endpoints.md](./api-endpoints.md) |
| Naming | [naming-conventions.md](./naming-conventions.md) |
| Mocking | [how-we-mock.md](./how-we-mock.md) |
| API excerpt | [openapi-excerpt.yaml](./openapi-excerpt.yaml) |
| Pack sync (CI) | `pytest tests/test_hitl_qa_docs_integrity.py` |

## Acceptance test (dry-run prompt → committed exemplar)

**Prompt:**

> Using `.cursor/rules/qa-ai-testing.mdc` + `docs/qa-ai-context/` (exemplar: `test_get_user_invalid_ids`), generate **only** one new test: mocked `get_user_by_id` returns 404 and empty JSON when `session.get` returns 404. Reuse `users_client` and `patch.object(session, "get")`. No new files.

**Reference implementation (on disk):** `tests/test_phase1_guardrails_smoke.py`

| Check | Result |
|-------|--------|
| Uses `users_client` + `patch.object(...session, "get")` | **Pass** |
| Asserts `timeout=10` and `/users/{id}` path | **Pass** |
| Status 404 and `{}` JSON body | **Pass** |
| No new `helpers/` or extra deps | **Pass** |
| Naming per [naming-conventions.md](./naming-conventions.md) | **Pass** |
| `ruff check` + `pylint` on `tests/` | **Pass** (CI on PR #19 + sign-off branch) |

**Outcome:** **Phase 1 verified** — use [phase2-trial-record.md](./phase2-trial-record.md) and [phase3-daily-workflow.md](./phase3-daily-workflow.md) on the next feature PR.

## Repeat this verify after pack changes

When `client/users_client.py`, fixtures, or guardrails change, re-run:

```bash
pytest tests/test_phase1_guardrails_smoke.py tests/test_hitl_qa_docs_integrity.py -q
```

Re-run the dry-run prompt or confirm the smoke test still matches the contract.