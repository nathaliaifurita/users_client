# Users Client

## Summary

Python client for the JSONPlaceholder users endpoint. `APIClient` lists users and fetches one user by id. Tests cover the successful responses, invalid ids, a mocked `503`, and the API key header.

## Installation

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`which python` should point at `.venv/bin/python`.

## Usage

```python
from client.users_client import APIClient

client = APIClient("https://jsonplaceholder.typicode.com", api_key="test-key")

users = client.get_all_users().json()
user = client.get_user_by_id(1).json()
```

`get_all_users` raises `requests.HTTPError` when the status is not successful. `get_user_by_id` returns the response so the caller can read `status_code`.

Run the tests with branch coverage:

```bash
pytest
```

## Author

nathaliafreire
# users_client
