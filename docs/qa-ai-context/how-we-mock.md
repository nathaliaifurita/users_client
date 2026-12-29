# How we mock (users_client)

**Default:** `unittest.mock` — no `responses` / `requests-mock` in repo.

## Pattern 1 — patch `session.get` in test

```python
with patch.object(users_client.session, "get", return_value=mock_response) as mock_get:
    result = users_client.get_all_users()
mock_get.assert_called_once_with(f"{users_client.base_url}/users", timeout=10)
```

Use `Mock` with `status_code`, `json.return_value`, `raise_for_status` as needed.

## Pattern 2 — fixture wraps patch

`users_client_unavailable` in `conftest.py`:

```python
with patch.object(users_client.session, "get", return_value=mock_response):
    yield users_client
```

## Pattern 3 — new `APIClient` instance in test

`test_user_requests_normalize_base_url_and_use_timeout` builds `APIClient(base_url)` to assert trailing-slash normalization — reuse when testing constructor behavior only.

## Do not

- Patch `requests.get` globally (session is on `APIClient.session`)
- Add Mox-style layers — keep tests flat per exemplar