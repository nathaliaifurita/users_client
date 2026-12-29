# HITL QA docs integrity audit

**Automated:** `pytest tests/test_hitl_qa_docs_integrity.py` (sections A, B, C, C5).

**Manual:** D — Phase 1 prompt smoke; E — Library `phase0-baseline.md` cross-link.

## When to re-run

After changes to `client/users_client.py`, `docs/qa-ai-context/*`, `.cursor/rules/*`, or CI workflows.

## D — Manual smoke

Repeat prompt from [phase1-verification.md](./phase1-verification.md) when exemplars or client contract change.