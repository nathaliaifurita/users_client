# pylint: disable=missing-module-docstring
from unittest.mock import Mock, patch

import pytest
import requests

from client.users_client import APIClient


def test_get_all_users(users_client):
    response = users_client.get_all_users()
    assert response.elapsed.total_seconds() < 2.0
    assert response.status_code == 200
    assert response.json() != []

    user = response.json()
    assert len(user) > 0
    assert {"id", "name", "email", "address"} <= user[0].keys()
    assert {"lat", "lng"} <= user[0]["address"]["geo"].keys()
    assert "@" in user[0]["email"] and "." in user[0]["email"]


def test_get_single_user_details(users_client):
    response = users_client.get_user_by_id(1)
    assert response.elapsed.total_seconds() < 2.0
    assert response.status_code == 200
    assert response.json() != []

    user = response.json()
    assert user["id"] == 1


@pytest.mark.parametrize("user_id", [0, -5, 99999])
def test_get_user_invalid_ids(users_client, user_id):
    response = users_client.get_user_by_id(user_id)
    assert response.status_code == 404
    assert response.json() == {}


def test_get_user_server_unavailable(users_client_unavailable):
    response = users_client_unavailable.get_user_by_id(1)
    assert response.status_code == 503
    assert response.json() == {}


def test_api_key_sets_authorization_header(users_client):
    client = APIClient(users_client.base_url, api_key="test-key")
    assert client.session.headers["Authorization"] == "Bearer test-key"


def test_client_sets_default_headers_without_optional_api_key(users_client):
    assert users_client.session.headers["Content-Type"] == "application/json"
    assert users_client.session.headers["Accept"] == "application/json"
    assert "Authorization" not in users_client.session.headers


@pytest.mark.parametrize(
    ("request_method", "request_args", "expected_path"),
    [
        ("get_all_users", (), "/users"),
        ("get_user_by_id", (1,), "/users/1"),
    ],
)
@pytest.mark.parametrize("trailing_slash", [False, True])
def test_user_requests_normalize_base_url_and_use_timeout(
    users_client, request_method, request_args, expected_path, trailing_slash
):
    base_url = users_client.base_url + ("/" if trailing_slash else "")
    client = APIClient(base_url)
    with patch.object(client.session, "get") as mock_get:
        response = getattr(client, request_method)(*request_args)

    assert response is mock_get.return_value
    mock_get.assert_called_once_with(
        f"{users_client.base_url}{expected_path}", timeout=10
    )


def test_get_all_users_checks_status_and_returns_response(users_client):
    response = Mock()
    with patch.object(users_client.session, "get", return_value=response) as mock_get:
        result = users_client.get_all_users()

    assert result is response
    mock_get.assert_called_once_with(f"{users_client.base_url}/users", timeout=10)
    response.raise_for_status.assert_called_once_with()


def test_get_user_by_id_returns_response_without_checking_status(users_client):
    response = Mock(status_code=404)
    with patch.object(users_client.session, "get", return_value=response) as mock_get:
        result = users_client.get_user_by_id(17)

    assert result is response
    mock_get.assert_called_once_with(f"{users_client.base_url}/users/17", timeout=10)
    response.raise_for_status.assert_not_called()


def test_get_all_users_raises_when_request_fails(users_client):
    mock_response = Mock(status_code=500)
    mock_response.raise_for_status.side_effect = requests.HTTPError("500 Server Error")
    with patch.object(users_client.session, "get", return_value=mock_response):  # noqa: SIM117
        with pytest.raises(requests.HTTPError):
            users_client.get_all_users()
