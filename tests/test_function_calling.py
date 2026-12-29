# pylint: disable=missing-module-docstring
from unittest.mock import Mock, patch

import pytest

from client.function_calling import ask_with_tools
from client.openai_chat import OpenAIChatClient
from client.user_status import GET_USER_STATUS_TOOL
from client.users_client import APIClient

USER_INPUT = "Is user alice@example.com active?"
TOOL_CALL_MESSAGE = {
    "role": "assistant",
    "content": None,
    "tool_calls": [
        {
            "id": "call_1",
            "type": "function",
            "function": {
                "name": "get_user_status",
                "arguments": '{"email": "alice@example.com"}',
            },
        }
    ],
}


def test_ask_with_tools_returns_text_when_model_does_not_call_a_tool():
    chat_client = OpenAIChatClient("test-key")
    users_client = APIClient("https://jsonplaceholder.typicode.com")

    with patch.object(
        chat_client,
        "complete",
        return_value={"role": "assistant", "content": "I can help with that."},
    ) as mock_complete:
        answer = ask_with_tools(chat_client, users_client, USER_INPUT)

    assert answer == "I can help with that."
    mock_complete.assert_called_once_with(
        [{"role": "user", "content": USER_INPUT}],
        tools=[GET_USER_STATUS_TOOL],
    )


def test_ask_with_tools_runs_lookup_and_sends_tool_result():
    chat_client = OpenAIChatClient("test-key")
    users_client = APIClient("https://jsonplaceholder.typicode.com")
    users_response = Mock()
    users_response.json.return_value = [{"email": "alice@example.com"}]

    with patch.object(
        chat_client,
        "complete",
        side_effect=[
            TOOL_CALL_MESSAGE,
            {"role": "assistant", "content": "Yes, alice@example.com is active."},
        ],
    ) as mock_complete, patch.object(
        users_client, "get_all_users", return_value=users_response
    ):
        answer = ask_with_tools(chat_client, users_client, USER_INPUT)

    assert answer == "Yes, alice@example.com is active."
    assert mock_complete.call_count == 2
    mock_complete.assert_any_call(
        [{"role": "user", "content": USER_INPUT}],
        tools=[GET_USER_STATUS_TOOL],
    )
    mock_complete.assert_called_with(
        [
            {"role": "user", "content": USER_INPUT},
            TOOL_CALL_MESSAGE,
            {
                "role": "tool",
                "tool_call_id": "call_1",
                "content": '{"status": "active"}',
            },
        ]
    )


def test_ask_with_tools_rejects_unknown_tool_name():
    chat_client = OpenAIChatClient("test-key")
    users_client = APIClient("https://jsonplaceholder.typicode.com")
    message = {
        "role": "assistant",
        "tool_calls": [
            {
                "id": "call_1",
                "function": {"name": "delete_user", "arguments": "{}"},
            }
        ],
    }

    with patch.object(chat_client, "complete", return_value=message), pytest.raises(
        ValueError, match="unknown tool name"
    ):
        ask_with_tools(chat_client, users_client, USER_INPUT)


@pytest.mark.parametrize("user_input", ["", None, 12])
def test_ask_with_tools_requires_a_non_empty_question(user_input):
    chat_client = OpenAIChatClient("test-key")
    users_client = APIClient("https://jsonplaceholder.typicode.com")

    with pytest.raises(ValueError, match="user_input must be a non-empty string"):
        ask_with_tools(chat_client, users_client, user_input)


def test_ask_with_tools_rejects_arguments_without_email():
    chat_client = OpenAIChatClient("test-key")
    users_client = APIClient("https://jsonplaceholder.typicode.com")
    message = {
        "role": "assistant",
        "tool_calls": [
            {
                "id": "call_1",
                "function": {"name": "get_user_status", "arguments": "{}"},
            }
        ],
    }

    with patch.object(chat_client, "complete", return_value=message), pytest.raises(
        ValueError, match="invalid argument JSON"
    ):
        ask_with_tools(chat_client, users_client, USER_INPUT)


def test_ask_with_tools_rejects_invalid_argument_json():
    chat_client = OpenAIChatClient("test-key")
    users_client = APIClient("https://jsonplaceholder.typicode.com")
    message = {
        "role": "assistant",
        "tool_calls": [
            {
                "id": "call_1",
                "function": {
                    "name": "get_user_status",
                    "arguments": "{not-json",
                },
            }
        ],
    }

    with patch.object(chat_client, "complete", return_value=message), pytest.raises(
        ValueError, match="invalid argument JSON"
    ):
        ask_with_tools(chat_client, users_client, USER_INPUT)
