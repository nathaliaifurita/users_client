# pylint: disable=missing-module-docstring
import pytest

from client.mailer import Mailer


def test_send_email_records_the_message():
    mailer = Mailer()

    result = mailer.send_email(
        to="me@example.com",
        subject="AI Summary",
        body="Refunds changed in May 2024.",
    )

    assert result == {
        "to": "me@example.com",
        "subject": "AI Summary",
        "body": "Refunds changed in May 2024.",
    }
    assert mailer.outbox == [result]


@pytest.mark.parametrize(
    ("to", "subject", "body", "field_name"),
    [
        ("", "AI Summary", "body", "to"),
        ("me@example.com", "", "body", "subject"),
        ("me@example.com", "AI Summary", "", "body"),
        (None, "AI Summary", "body", "to"),
        ("me@example.com", None, "body", "subject"),
        ("me@example.com", "AI Summary", None, "body"),
    ],
)
def test_send_email_requires_non_empty_fields(to, subject, body, field_name):
    mailer = Mailer()

    with pytest.raises(ValueError, match=f"{field_name} must be a non-empty string"):
        mailer.send_email(to=to, subject=subject, body=body)
