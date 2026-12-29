# Phase 4 — Assertion audit (Pytest)

**SUT:** `client/users_client.py` — `APIClient` methods.

## Deliberate-break procedure

1. `pytest tests/test_users_client.py` → green
2. Break SUT in `client/` (one theme):
   - **Happy list:** remove `raise_for_status()` call in `get_all_users`
   - **404 path:** make `get_user_by_id` call `raise_for_status()` when tests expect raw 404
   - **URL:** change path segment `/users` → `/user`
3. Run targeted test → must **fail**
4. Revert SUT → green
5. Record in [phase4-audit-record.md](./phase4-audit-record.md)

```bash
pytest tests/test_users_client.py::test_get_all_users_raises_when_request_fails -q
pytest tests/test_users_client.py::test_get_user_invalid_ids -q
```

## Merge gate

- [ ] Each new test theme failed on SUT break
- [ ] PR template Phase 4 boxes checked