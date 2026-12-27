# pylint: disable=missing-module-docstring
from unittest.mock import Mock, patch

import pytest
import requests

from client.users_client import APIClient


@pytest.mark.usefixtures("users_client")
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


@pytest.mark.usefixtures("users_client")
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


def test_get_user_server_unavailable(users_client_unavailable, assert_get_request):
    response = assert_get_request(
        users_client_unavailable,
        lambda: users_client_unavailable.get_user_by_id(1),
        "https://jsonplaceholder.typicode.com/users/1",
    )
    assert response.status_code == 503
    assert response.json() == {}


def test_api_key_sets_authorization_header():
    client = APIClient("https://jsonplaceholder.typicode.com", api_key="test-key")
    assert client.session.headers["Authorization"] == "Bearer test-key"


def test_get_all_users_normalizes_base_url_and_uses_timeout(
    base_url, assert_get_request
):
    client = APIClient(base_url)
    with patch.object(client.session, "get"):
        assert_get_request(client, client.get_all_users, "https://example.test/users")


def test_get_user_by_id_normalizes_base_url_and_uses_timeout(
    base_url, assert_get_request
):
    client = APIClient(base_url)
    with patch.object(client.session, "get"):
        assert_get_request(
            client,
            lambda: client.get_user_by_id(1),
            "https://example.test/users/1",
        )


def test_get_all_users_raises_when_request_fails(users_client):
    mock_response = Mock(status_code=500)
    mock_response.raise_for_status.side_effect = requests.HTTPError("500 Server Error")
    with patch.object(users_client.session, "get", return_value=mock_response):
        with pytest.raises(requests.HTTPError):
            users_client.get_all_users()
