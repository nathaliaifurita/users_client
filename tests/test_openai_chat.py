# pylint: disable=missing-module-docstring
from unittest.mock import Mock, patch

import pytest
import requests

from client.openai_chat import OPENAI_CHAT_COMPLETIONS_URL, OpenAIChatClient


def test_client_sets_auth_headers_and_default_model():
    client = OpenAIChatClient("test-key")

    assert client.model == "gpt-4o-mini"
    assert client.session.headers["Authorization"] == "Bearer test-key"
    assert client.session.headers["Content-Type"] == "application/json"
    assert client.session.headers["Accept"] == "application/json"


def test_client_accepts_model_override():
    client = OpenAIChatClient("test-key", model="gpt-4o")

    assert client.model == "gpt-4o"


def test_client_requires_api_key():
    with pytest.raises(ValueError, match="api_key is required"):
        OpenAIChatClient("")


@pytest.mark.parametrize("messages", [[], None, "hello"])
def test_chat_requires_a_non_empty_message_list(messages):
    client = OpenAIChatClient("test-key")

    with pytest.raises(ValueError, match="messages must be a non-empty list"):
        client.chat(messages)


def test_chat_posts_messages_and_returns_assistant_text():
    client = OpenAIChatClient("test-key", model="gpt-4o")
    response = Mock()
    response.json.return_value = {
        "choices": [{"message": {"content": "Hello there!"}}]
    }

    with patch.object(client.session, "post", return_value=response) as mock_post:
        result = client.chat([{"role": "user", "content": "Hello"}])

    assert result == "Hello there!"
    mock_post.assert_called_once_with(
        OPENAI_CHAT_COMPLETIONS_URL,
        json={
            "model": "gpt-4o",
            "messages": [{"role": "user", "content": "Hello"}],
        },
        timeout=30,
    )
    response.raise_for_status.assert_called_once_with()


def test_complete_posts_tools_and_returns_assistant_message():
    client = OpenAIChatClient("test-key", model="gpt-4o")
    response = Mock()
    message = {"role": "assistant", "tool_calls": [{"id": "call_abc"}]}
    response.json.return_value = {"choices": [{"message": message}]}
    tools = [
        {
            "type": "function",
            "function": {"name": "get_user_status"},
        }
    ]

    with patch.object(client.session, "post", return_value=response) as mock_post:
        result = client.complete(
            [{"role": "user", "content": "Is alice active?"}],
            tools=tools,
        )

    assert result == message
    mock_post.assert_called_once_with(
        OPENAI_CHAT_COMPLETIONS_URL,
        json={
            "model": "gpt-4o",
            "messages": [{"role": "user", "content": "Is alice active?"}],
            "tools": tools,
            "tool_choice": "auto",
        },
        timeout=30,
    )
    response.raise_for_status.assert_called_once_with()


def test_chat_raises_for_unsuccessful_api_response():
    client = OpenAIChatClient("test-key")
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("401 Unauthorized")

    with patch.object(
        client.session, "post", return_value=response
    ), pytest.raises(requests.HTTPError, match="401 Unauthorized"):
        client.chat([{"role": "user", "content": "Hello"}])
