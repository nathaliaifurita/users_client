---
name: "GPT function calling"
overview: "Add a requests-based Chat Completions tool-calling loop that lets the model invoke a Python get_user_status lookup against the existing users API, then returns a final assistant answer."
todos:
  - id: "chat-complete"
    content: "Add OpenAIChatClient.complete() with optional tools; keep chat() returning content"
    status: completed
  - id: "user-status-tool"
    content: "Add get_user_status tool schema and users-API email lookup"
    status: completed
  - id: "tool-loop"
    content: "Add ask_with_tools() to run tool calls and request the final answer"
    status: completed
  - id: "function-calling-tests"
    content: "Add mocked tests for complete(), get_user_status(), and the tool loop"
    status: completed
  - id: "readme-function-calling"
    content: "Document function calling usage in the README"
    status: completed
isProject: false
---

# GPT function calling for user status

## Goal

Let the chat model decide when to call Python, run `get_user_status(email)` against the existing users API, then send the tool result back for a final answer. Keep the current [`OpenAIChatClient.chat()`](client/openai_chat.py) contract so RAG stays unchanged.

## Decisions

- Use current Chat Completions `tools` / `tool_calls`, not legacy `functions` / `function_call`.
- Stay on `requests`. Do not add the OpenAI SDK.
- Default chat model stays `gpt-4o-mini`. Callers can pass `model="gpt-4o"`.
- `get_user_status` looks up the email with [`APIClient.get_all_users()`](client/users_client.py). JSONPlaceholder users have no status field, so a matching email is `"active"` and a missing email is `"inactive"`. Match emails case-insensitively.
- Default users base URL: `https://jsonplaceholder.typicode.com`.

## Implementation

### [`client/openai_chat.py`](client/openai_chat.py)

- Keep `chat(messages)` returning `message.content`.
- Add `complete(messages, tools=None)` that posts the same payload, plus `tools` and `tool_choice="auto"` when tools are given, and returns the assistant message dict.
- `chat()` can call `complete()` and return `content`.

### New [`client/user_status.py`](client/user_status.py)

- `GET_USER_STATUS_TOOL`: name `get_user_status`, description, `email` string parameter, required.
- `get_user_status(email, users_client)`: `GET /users`, return `{"status": "active"}` or `{"status": "inactive"}`.
- Reject empty or non-string `email`.

### New [`client/function_calling.py`](client/function_calling.py)

- `ask_with_tools(chat_client, users_client, user_input)`:
  1. Call `complete()` with the user message and `GET_USER_STATUS_TOOL`.
  2. If there are no `tool_calls`, return assistant `content`.
  3. For each tool call named `get_user_status`, parse JSON arguments, run `get_user_status`, and append a `role: tool` message with `tool_call_id`.
  4. Call `complete()` again with the original user message, the assistant tool-call message, and the tool results.
  5. Return the final assistant text.
- Unknown tool names or invalid argument JSON raise `ValueError`.

## Tests

Mock OpenAI and users HTTP, same style as [`tests/test_openai_chat.py`](tests/test_openai_chat.py):

- [`tests/test_openai_chat.py`](tests/test_openai_chat.py): `complete()` sends `tools` / `tool_choice` and returns the assistant message; existing `chat()` tests still pass.
- [`tests/test_user_status.py`](tests/test_user_status.py): found email is active, missing email is inactive, invalid email raises.
- [`tests/test_function_calling.py`](tests/test_function_calling.py): no tool call returns text; tool call runs the lookup and sends the tool result on the second completion; unknown tool and bad JSON raise.

No live OpenAI calls in pytest. Users lookup tests mock `get_all_users()`.

## Docs

Update [`README.md`](README.md): new modules, a short usage sample for `ask_with_tools()`, and a note that `chat()` is unchanged.

## Verify

1. `ruff check client tests`
2. `pytest`
3. Coverage for `client` stays at or above 80%
