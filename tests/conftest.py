# pylint: disable=missing-module-docstring
import json
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from client.users_client import APIClient


@pytest.fixture
def users_client():
    return APIClient("https://jsonplaceholder.typicode.com")


@pytest.fixture(params=["https://example.test", "https://example.test/"])
def base_url(request):
    """Provide base URLs with and without a trailing slash."""
    return request.param


@pytest.fixture
def assert_get_request():
    """Return a helper that checks a GET request and its response."""

    def _assert_get_request(client, make_request, expected_url):
        """Invoke a request and verify its response, URL, and timeout."""
        response = make_request()
        assert response is client.session.get.return_value
        client.session.get.assert_called_once_with(expected_url, timeout=10)
        return response

    return _assert_get_request


FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def user_payload():
    return json.loads((FIXTURES_DIR / "users.json").read_text())


@pytest.fixture
def users_client_unavailable(users_client):  # pylint: disable=redefined-outer-name
    mock_response = Mock(status_code=503)
    mock_response.json.return_value = {}
    with patch.object(users_client.session, "get", return_value=mock_response):
        yield users_client
