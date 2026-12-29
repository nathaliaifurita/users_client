# Phase 2 trial — diff-first workflow record

**Date:** 2026-12-29  
**Scope:** Document diff-first process using **existing** mock contract tests in `test_users_client.py` (retrospective + template for next PR).

## Inputs

| Input | Source |
|-------|--------|
| AC | `get_user_by_id` returns raw response; `get_all_users` raises on HTTP error |
| Diff | `client/users_client.py` (treat as SUT) |
| Rules | `.cursor/rules/qa-ai-testing.mdc` |
| Exemplar | `test_get_user_by_id_returns_response_without_checking_status` |

## Test plan (abbreviated)

| ID | type | Expected | Batch |
|----|------|----------|-------|
| TC-01 | unit | `get` called with `/users/17`, timeout 10 | 1 |
| TC-02 | unit | `get_all_users` calls `raise_for_status` | 1 |
| TC-03 | unit | `HTTPError` propagates from `get_all_users` | 2 |

**Implemented in:** `tests/test_users_client.py` (pre-pilot suite).

## Human audit

| Check | Result |
|-------|--------|
| Mock asserts URL + timeout | Pass |
| Deliberate-break documented in Phase 4 | Pass |
| AI-assisted (this rollout) | **Y** |
| Assertions manually verified | **Y** |

## Next

On the next feature PR: paste actual `git diff`, ≤2 batches, link this record.