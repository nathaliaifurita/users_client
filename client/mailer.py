"""Record outbound email in memory instead of sending real mail."""


def _require_text(value, field_name):
    """Return a non-empty string field or raise ValueError."""
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must be a non-empty string")
    return value


class Mailer:  # pylint: disable=too-few-public-methods
    """Keep sent messages in an in-memory outbox."""

    def __init__(self):
        """Create an empty outbox."""
        self.outbox = []

    def send_email(self, to, subject, body):
        """Append one message to the outbox and return the stored record."""
        message = {
            "to": _require_text(to, "to"),
            "subject": _require_text(subject, "subject"),
            "body": _require_text(body, "body"),
        }
        self.outbox.append(message)
        return message
