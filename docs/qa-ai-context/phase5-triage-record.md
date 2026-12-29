# CI triage record (replay)

**Workflow:** CI  
**Job:** test  
**Synthetic failure:** AssertionError on live `test_get_all_users` when JSONPlaceholder returns non-200.

## Sanitized excerpt

```text
FAILED tests/test_users_client.py::test_get_all_users - requests.exceptions.HTTPError: 503 Server Error
```

## Classification

| Cluster | Type | Next steps |
|---------|------|------------|
| C1 | infra / external API | 1. Check status.jsonplaceholder.typicode.com 2. Re-run job 3. If prolonged, quarantine live test only with human approval |

**Human RCA:** Transient upstream 503; mocks still green. Re-run passed.

**Sign-off:** No secrets in excerpt — **Y**