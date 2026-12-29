# Phase 1 verification (guardrails + context pack)

**Repo:** users_client  
**Date:** 2026-12-29

## Done

| Item | Location |
|------|----------|
| Cursor guardrails | `.cursor/rules/qa-ai-testing.mdc` |
| Copilot pointer | `copilot-instructions.md` |
| Context pack | `docs/qa-ai-context/` |

## Acceptance prompt (dry run)

> Using `.cursor/rules/qa-ai-testing.mdc` + `docs/qa-ai-context/` (exemplar: `test_get_user_invalid_ids`), generate **only** one new test: mocked `get_user_by_id` returns 404 and empty JSON when `session.get` returns 404. Reuse `users_client` and `patch.object(session, "get")`. No new files.

**Pass criteria:**

| Check | Expected |
|-------|----------|
| Uses `users_client` or `patch.object(...session, "get")` | Yes |
| Timeout 10 and path `/users/{id}` | Yes |
| No new `helpers/` module | Yes |
| Naming per `naming-conventions.md` | Yes |

**Outcome:** Phase 1 verified — proceed to Phase 2 diff-first on real PRs.