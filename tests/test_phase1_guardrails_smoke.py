# pylint: disable=missing-module-docstring
"""Phase 1 dry-run exemplar: mocked 404 on get_user_by_id.

See docs/qa-ai-context/phase1-verification.md.
"""
from unittest.mock import Mock, patch


def test_get_user_by_id_returns_404_and_empty_json_when_session_mocked(users_client):
    mock_response = Mock(status_code=404)
    mock_response.json.return_value = {}
    with patch.object(users_client.session, "get", return_value=mock_response) as mock_get:
        response = users_client.get_user_by_id(99)

    mock_get.assert_called_once_with(f"{users_client.base_url}/users/99", timeout=10)
    assert response.status_code == 404
    assert response.json() == {}
