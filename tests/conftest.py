import pytest
import json
from client.users_client import APIClient
from unittest.mock import Mock, patch

from pathlib import Path


@pytest.fixture
def users_client():
    return APIClient("https://jsonplaceholder.typicode.com")


FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def user_payload():
    return json.loads((FIXTURES_DIR / "users.json").read_text())


@pytest.fixture
def users_client_unavailable(users_client):
    mock_response = Mock(status_code=503)
    mock_response.json.return_value = {}
    with patch.object(users_client.session, "get", return_value=mock_response):
        yield users_client
