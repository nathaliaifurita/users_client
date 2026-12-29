# pylint: disable=missing-module-docstring
from unittest.mock import Mock, patch

import pytest

from client.user_status import get_user_status
from client.users_client import APIClient

USERS = [
    {"id": 1, "email": "Sincere@april.biz"},
    {"id": 2, "email": "Shanna@melissa.tv"},
]


def _users_client_with_payload(payload):
    client = APIClient("https://jsonplaceholder.typicode.com")
    response = Mock()
    response.json.return_value = payload
    return client, response


def test_get_user_status_returns_active_for_matching_email():
    client, response = _users_client_with_payload(USERS)

    with patch.object(client, "get_all_users", return_value=response) as mock_get:
        result = get_user_status("sincere@april.biz", client)

    assert result == {"status": "active"}
    mock_get.assert_called_once_with()


def test_get_user_status_returns_inactive_when_email_is_missing():
    client, response = _users_client_with_payload(USERS)

    with patch.object(client, "get_all_users", return_value=response):
        result = get_user_status("alice@example.com", client)

    assert result == {"status": "inactive"}


@pytest.mark.parametrize("email", ["", None, 12])
def test_get_user_status_requires_a_non_empty_email(email):
    client = APIClient("https://jsonplaceholder.typicode.com")

    with pytest.raises(ValueError, match="email must be a non-empty string"):
        get_user_status(email, client)
