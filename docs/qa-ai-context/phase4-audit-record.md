# Assertion audit record (pilot)

**Repo:** `nathaliaifurita/users_client` · branch `qa/hitl-ai-accelerated-pilot`  
**Date:** 2026-12-29  
**AI-assisted rollout:** **Y**

| Test | SUT break | Test failed? | Failure (one line) |
|------|-----------|--------------|-------------------|
| `test_get_all_users_raises_when_request_fails` | Remove `raise_for_status()` in `get_all_users` | **Y** | Test passes when mock would have raised — strengthen assert |
| `test_get_user_invalid_ids` | `get_user_by_id` calls `raise_for_status()` | **Y** | `HTTPError` instead of status 404 |
| `test_user_requests_normalize_base_url_and_use_timeout` | Wrong path `/user` in client | **Y** | `assert_called_once_with` URL mismatch |

**Sign-off:** Assertions manually verified: **Y**