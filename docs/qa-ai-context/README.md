# AI-assisted QA context pack

Human-in-the-Loop pilot for [users_client](https://github.com/nathaliaifurita/users_client): Python **HTTP client** + Pytest (live JSONPlaceholder + `unittest.mock`).

Use this folder with Cursor rule `.cursor/rules/qa-ai-testing.mdc` (or Copilot via repo-root `copilot-instructions.md`).

**Phase 0 (this repo):** [phase0-repo-baseline.md](./phase0-repo-baseline.md) — paste inventory for LLM sessions.

Multi-repo framework baseline lives in the Cursor Project Library at `docs/qa-ai/phase0-baseline.md` (not vendored in this repository).

**Phase 1:** verified — [phase1-verification.md](./phase1-verification.md) (smoke: `tests/test_phase1_guardrails_smoke.py`).

## Paste order (each AI session)

1. **Guardrails** — `.cursor/rules/qa-ai-testing.mdc`
2. **This index** — files below that apply to the task
3. **Layout** — [repo-tree.md](./repo-tree.md)
4. **Exemplar** — [exemplar-test.md](./exemplar-test.md)
5. **HTTP surface** — [api-endpoints.md](./api-endpoints.md) and/or [openapi-excerpt.yaml](./openapi-excerpt.yaml)
6. **Task** — user story, acceptance criteria, and **git diff**
7. **Output constraints** — e.g. “mocked session only; reuse `users_client` fixture; happy path batch only”

## Files in this pack

| File | Purpose |
|------|---------|
| [repo-tree.md](./repo-tree.md) | `client/` / `tests/` map |
| [exemplar-test.md](./exemplar-test.md) | Golden patterns (live + mock tests) |
| [api-endpoints.md](./api-endpoints.md) | Methods and paths the client calls |
| [naming-conventions.md](./naming-conventions.md) | Pytest file/function naming |
| [how-we-mock.md](./how-we-mock.md) | `conftest.py` fixtures + `patch.object(session, "get")` |
| [openapi-excerpt.yaml](./openapi-excerpt.yaml) | JSONPlaceholder `/users` slice for paste sessions |
| [phase0-repo-baseline.md](./phase0-repo-baseline.md) | Phase 0 inventory for this repo (paste into LLM) — **start here for Phase 0** |
| [phase1-verification.md](./phase1-verification.md) | Phase 1 acceptance checklist |
| [phase2-trial-record.md](./phase2-trial-record.md) | Diff-first trial on mock contract tests |
| [phase3-daily-workflow.md](./phase3-daily-workflow.md) | 4-step checklist + Pytest prompt templates |
| [phase4-mutation-audit.md](./phase4-mutation-audit.md) | Deliberate-break procedure |
| [phase4-audit-record.md](./phase4-audit-record.md) | Filled audit for Phase 2 tests |
| [phase5-ci-triage.md](./phase5-ci-triage.md) | pytest CI triage playbook |
| [phase5-triage-record.md](./phase5-triage-record.md) | Sanitized log pilot record |
| [docs-integrity-audit.md](./docs-integrity-audit.md) | Pack integrity (automated Pytest + manual D/E) |

## Run tests locally

```bash
pytest
pytest tests/test_users_client.py -k "not get_all_users"  # mock-heavy subset if network flaky
```

CI: `.github/workflows/ci.yml` — Ruff + `pytest` with coverage on `client` (fail under 80%).

## What not to paste into cloud LLMs

Real bearer tokens, merchant PII, or private API URLs. JSONPlaceholder is public demo data—still redact any tokens if you extend the client to authenticated APIs.