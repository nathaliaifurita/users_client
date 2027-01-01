# Exemplar tests (patterns to copy)

Open paths in the IDE; paste excerpts only when needed.

## 1. Parametrized live API — invalid IDs → 404

**Path:** `tests/test_users_client.py` — `test_get_user_invalid_ids`

**Pattern:**

- `@pytest.mark.parametrize("user_id", [0, -5, 99999])`
- Uses `users_client` fixture
- Assert `status_code == 404` and `response.json() == {}`

**When to use:** negative paths for `get_user_by_id` (no `raise_for_status` on method).

## 2. Live integration — list users shape

**Path:** `tests/test_users_client.py` — `test_get_all_users`

**Pattern:**

- Calls `get_all_users()` (raises on non-success)
- Asserts status, non-empty list, required JSON keys (`id`, `name`, `email`, `address`, geo)

**When to use:** contract smoke against JSONPlaceholder.

## 3. Mock session — URL, timeout, no status check

**Path:** `tests/test_users_client.py` — `test_get_user_by_id_returns_response_without_checking_status`

**Pattern:**

- `patch.object(client.session, "get", return_value=Mock(status_code=404))`
- Assert `raise_for_status` **not** called on `get_user_by_id`

**When to use:** unit tests for client wiring.

## 4. Mock session — raise_for_status on list

**Path:** `tests/test_users_client.py` — `test_get_all_users_raises_when_request_fails`

**Pattern:**

- Mock `raise_for_status.side_effect = requests.HTTPError(...)`
- `pytest.raises(requests.HTTPError)`

**When to use:** error propagation for `get_all_users`.

## 5. Phase 1 guardrails smoke — mocked 404 (canonical dry-run output)

**Path:** `tests/test_phase1_guardrails_smoke.py`

**Pattern:**

- `Mock(status_code=404)` + `json.return_value = {}`
- `patch.object(users_client.session, "get", ...)`
- Assert `called_once_with(..., timeout=10)`

**When to use:** validating AI drafts follow Phase 1 rules without live JSONPlaceholder.

## 6. Fixture-level patch — unavailable server

**Path:** `tests/conftest.py` — `users_client_unavailable`

**Pattern:**

- Yields `users_client` with `session.get` patched to 503 + empty JSON

**When to use:** reuse 503 scenario without duplicating patch boilerplate.