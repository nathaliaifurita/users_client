---
name: "Agent summarize email"
overview: "Add a testable multi-step flow that searches Qdrant, builds the existing context prompt, asks chat for a summary, and records the email in an in-memory outbox."
todos:
  - id: "in-memory-mailer"
    content: "Add Mailer.send_email() that records messages in an in-memory outbox"
    status: completed
  - id: "summarize-and-email"
    content: "Add summarize_and_email() using search, build_prompt, chat, and the mailer"
    status: completed
  - id: "agent-flow-tests"
    content: "Add mocked tests for the mailer and the summarize-and-email flow"
    status: completed
  - id: "readme-agent-flow"
    content: "Document the agent flow and in-memory mailer in the README"
    status: completed
isProject: false
---

# Summarize recent docs and email the summary

## Goal

Add a modular Python flow for "summarize recent docs and email me a summary." Reuse [`RagClient.search()`](client/rag.py), [`build_prompt()`](client/rag.py), and [`OpenAIChatClient.chat()`](client/openai_chat.py). Do not send real mail.

## Decisions

- Reuse the current Q&A `build_prompt()` unchanged.
- Send that prompt string as one chat user message.
- `send_email()` writes to an in-memory outbox. No SMTP, no new packages.
- Default recipient stays `me@example.com`, matching the snippet. Callers can override `to`.
- Default subject stays `AI Summary`.

## Implementation

### New [`client/mailer.py`](client/mailer.py)

- `Mailer` keeps `self.outbox = []`.
- `send_email(to, subject, body)` appends `{"to", "subject", "body"}` and returns that record.
- Reject empty `to`, `subject`, or `body`.

### New [`client/agent_flow.py`](client/agent_flow.py)

- `summarize_and_email(user_input, rag_client, chat_client, mailer, to="me@example.com")`:
  1. `context = rag_client.search(user_input)`
  2. `summary_prompt = build_prompt(user_input, context)`
  3. `summary = chat_client.chat([{"role": "user", "content": summary_prompt}])`
  4. `mailer.send_email(to=to, subject="AI Summary", body=summary)`
  5. Return `"Summary emailed successfully."`
- Reject empty or non-string `user_input`.
- Leave `RagClient.ask()`, `build_prompt()`, and function calling unchanged.

## Tests

Mock RAG search and chat HTTP, same style as [`tests/test_rag.py`](tests/test_rag.py):

- [`tests/test_mailer.py`](tests/test_mailer.py): send records the message; empty fields raise.
- [`tests/test_agent_flow.py`](tests/test_agent_flow.py): search, prompt, chat, and mail run in order; outbox gets the summary; default recipient is `me@example.com`; invalid `user_input` raises.

No live Qdrant, OpenAI, or email in pytest.

## Docs

Update [`README.md`](README.md): new modules and a short `summarize_and_email()` sample. Note that mail is recorded in memory.

## Verify

1. `ruff check client tests`
2. `pytest`
3. Coverage for `client` stays at or above 80%
