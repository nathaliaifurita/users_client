# Naming conventions (Pytest / this repo)

## Files

| Layer | Pattern | Example |
|-------|---------|---------|
| Test module | `test_<subject>.py` | `test_users_client.py` |
| Integrity | `test_hitl_qa_docs_integrity.py` | Pack sync |
| Fixtures | `tests/fixtures/<name>.json` | `users.json` |

## Functions

- `test_<outcome>_<condition>` or `test_<behavior>` — e.g. `test_get_user_invalid_ids`, `test_api_key_sets_authorization_header`
- Parametrize tuple names in `@pytest.mark.parametrize` for clarity

## Fixtures (`conftest.py`)

| Name | Role |
|------|------|
| `users_client` | Default `APIClient` against JSONPlaceholder |
| `user_payload` | Loaded JSON from `fixtures/users.json` |
| `users_client_unavailable` | Patched 503 responses |

## What AI must not invent

- `tests/utils.py` or duplicate clients outside `client/users_client.py`
- Alternate fixture names without updating `conftest.py`
- New env var reads in client without README update