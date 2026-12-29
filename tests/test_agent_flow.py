# pylint: disable=missing-module-docstring
from unittest.mock import Mock, patch

import pytest

from client.agent_flow import summarize_and_email
from client.mailer import Mailer
from client.openai_chat import OpenAIChatClient
from client.rag import RagClient, build_prompt

USER_INPUT = "summarize recent docs and email me a summary"
MATCHES = [
    {"payload": {"text": "Refund policy updated in May 2024"}},
    {"payload": {"text": "How to reset a user password"}},
]


def test_summarize_and_email_searches_summarizes_and_records_mail():
    rag_client = RagClient("test-key")
    chat_client = OpenAIChatClient("test-key")
    mailer = Mailer()
    expected_prompt = build_prompt(USER_INPUT, MATCHES)

    with patch.object(rag_client, "search", return_value=MATCHES) as mock_search, patch.object(
        chat_client, "chat", return_value="Refunds changed in May 2024."
    ) as mock_chat:
        result = summarize_and_email(USER_INPUT, rag_client, chat_client, mailer)

    assert result == "Summary emailed successfully."
    mock_search.assert_called_once_with(USER_INPUT)
    mock_chat.assert_called_once_with(
        [{"role": "user", "content": expected_prompt}]
    )
    assert mailer.outbox == [
        {
            "to": "me@example.com",
            "subject": "AI Summary",
            "body": "Refunds changed in May 2024.",
        }
    ]


def test_summarize_and_email_uses_override_recipient():
    rag_client = Mock()
    rag_client.search.return_value = MATCHES
    chat_client = Mock()
    chat_client.chat.return_value = "Summary text"
    mailer = Mailer()

    summarize_and_email(
        USER_INPUT,
        rag_client,
        chat_client,
        mailer,
        to="team@example.com",
    )

    assert mailer.outbox[0]["to"] == "team@example.com"


@pytest.mark.parametrize("user_input", ["", None, 12])
def test_summarize_and_email_requires_a_non_empty_question(user_input):
    with pytest.raises(ValueError, match="user_input must be a non-empty string"):
        summarize_and_email(user_input, Mock(), Mock(), Mailer())
