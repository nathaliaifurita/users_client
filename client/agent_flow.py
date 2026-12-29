"""Search indexed docs, summarize them, and record the summary email."""

from client.rag import build_prompt

DEFAULT_EMAIL_TO = "me@example.com"
SUMMARY_EMAIL_SUBJECT = "AI Summary"
SUCCESS_MESSAGE = "Summary emailed successfully."


def summarize_and_email(
    user_input,
    rag_client,
    chat_client,
    mailer,
    to=DEFAULT_EMAIL_TO,
):
    """Search docs, build a prompt, summarize with chat, and record the email."""
    if not isinstance(user_input, str) or not user_input:
        raise ValueError("user_input must be a non-empty string")

    context = rag_client.search(user_input)
    summary_prompt = build_prompt(user_input, context)
    summary = chat_client.chat([{"role": "user", "content": summary_prompt}])
    mailer.send_email(to=to, subject=SUMMARY_EMAIL_SUBJECT, body=summary)
    return SUCCESS_MESSAGE
