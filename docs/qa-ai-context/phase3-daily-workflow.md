# Phase 3 — Daily 4-step workflow

| Step | You | AI |
|------|-----|-----|
| 1. Diff + ticket | Paste AC + **git diff** | Test plan table |
| 2. Modular drafts | Edit fixtures, asserts; run `pytest` | Batch 1 happy → Batch 2 edges |
| 3. Assertion audit | Deliberate SUT break | No LLM in CI |
| 4. Maintenance | Review doc diffs | Sync `api-endpoints.md`, integrity tests |

## Paste order

1. `.cursor/rules/qa-ai-testing.mdc`
2. `docs/qa-ai-context/README.md`
3. `exemplar-test.md` path for the layer
4. `api-endpoints.md` if HTTP changed
5. Unified diff + AC

### Test plan prompt (Pytest)

```text
Stack: Python, pytest, requests APIClient in client/users_client.py.
Rules: @.cursor/rules/qa-ai-testing.mdc
Exemplar: tests/test_users_client.py::test_get_user_invalid_ids

Tasks: summarize diff; risks; table ID | type | preconditions | expected; batch 1 vs 2.

Diff: [paste]
AC: [paste]
```

### Happy path batch

```text
Generate ONLY Batch 1 IDs. Reuse tests/conftest.py and patch.object(session, "get").
No new dependencies. One assertion theme per test.
```

**PR template:** fill `AI-assisted` and `Assertions manually verified` lines.