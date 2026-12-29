# API endpoints (client contract)

Base URL in tests: `https://jsonplaceholder.typicode.com` (trailing slash stripped in `APIClient`).

| Method | Path | Client method | Success behavior | Notes |
|--------|------|---------------|------------------|-------|
| `GET` | `/users` | `get_all_users()` | 200 + JSON array; calls `raise_for_status()` | Timeout 10s |
| `GET` | `/users/{id}` | `get_user_by_id(user_id)` | Returns raw `Response`; caller checks status | 404 → `{}` for invalid ids (JSONPlaceholder) |

## Session headers

| Header | When |
|--------|------|
| `Content-Type: application/json` | Always |
| `Accept: application/json` | Always |
| `Authorization: Bearer {api_key}` | When `api_key` passed to `APIClient` |

## Equivalent curl

```bash
curl -s -H "Accept: application/json" "https://jsonplaceholder.typicode.com/users"
curl -s -H "Accept: application/json" "https://jsonplaceholder.typicode.com/users/1"
```