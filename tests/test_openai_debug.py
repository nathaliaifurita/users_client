# pylint: disable=missing-module-docstring
from unittest.mock import Mock, patch

import pytest
import requests

from client.openai_chat import OpenAIChatClient
from client.openai_debug import count_tokens, post_openai, truncate_to_token_budget
from client.openai_embeddings import OpenAIEmbeddingsClient


def test_count_tokens_returns_positive_count_for_text():
    assert count_tokens("refund policy", "gpt-4o-mini") > 0
    assert count_tokens({"question": "refund"}, "unknown-model") > 0


def test_truncate_to_token_budget_keeps_short_text():
    assert truncate_to_token_budget("refund", "unknown-model", 50) == "refund"


def test_post_openai_retries_after_rate_limit():
    session = Mock()
    limited = Mock(status_code=429)
    success = Mock(status_code=200)
    session.post.side_effect = [limited, success]

    with patch("tenacity.nap.time.sleep"):
        response = post_openai(
            session,
            "https://api.openai.com/v1/chat/completions",
            {},
        )

    assert response is success
    assert session.post.call_count == 2
    success.raise_for_status.assert_called_once_with()


def test_post_openai_does_not_retry_unauthorized():
    session = Mock()
    unauthorized = Mock(status_code=401)
    unauthorized.raise_for_status.side_effect = requests.HTTPError("401 Unauthorized")
    session.post.return_value = unauthorized

    with pytest.raises(requests.HTTPError, match="401 Unauthorized"):
        post_openai(session, "https://api.openai.com/v1/chat/completions", {})

    session.post.assert_called_once()


def test_chat_logs_input_and_output_without_api_key(caplog):
    client = OpenAIChatClient("secret-test-key")
    response = Mock(status_code=200)
    response.json.return_value = {
        "choices": [{"message": {"content": "Hello there!"}}]
    }

    with patch.object(client.session, "post", return_value=response), caplog.at_level(
        "INFO"
    ):
        result = client.chat([{"role": "user", "content": "Hello"}])

    assert result == "Hello there!"
    assert "Hello" in caplog.text
    assert "Hello there!" in caplog.text
    assert "secret-test-key" not in caplog.text
    assert "input_tokens=" in caplog.text


def test_embed_retries_after_server_error():
    client = OpenAIEmbeddingsClient("test-key")
    limited = Mock(status_code=503)
    success = Mock(status_code=200)
    success.json.return_value = {"data": [{"embedding": [0.1, 0.2]}]}

    with patch.object(
        client.session, "post", side_effect=[limited, success]
    ), patch("tenacity.nap.time.sleep"):
        result = client.embed("refund policy")

    assert result == [0.1, 0.2]
