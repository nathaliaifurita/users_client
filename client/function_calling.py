"""Let the chat model call get_user_status, then answer with the tool result."""

import json

from client.user_status import GET_USER_STATUS_TOOL, get_user_status


def ask_with_tools(chat_client, users_client, user_input):
    """Ask a question, run any get_user_status tool calls, and return the answer."""
    if not isinstance(user_input, str) or not user_input:
        raise ValueError("user_input must be a non-empty string")

    messages = [{"role": "user", "content": user_input}]
    assistant_message = chat_client.complete(messages, tools=[GET_USER_STATUS_TOOL])
    tool_calls = assistant_message.get("tool_calls") or []
    if not tool_calls:
        return assistant_message.get("content")

    tool_messages = []
    for tool_call in tool_calls:
        function = tool_call.get("function") or {}
        if function.get("name") != "get_user_status":
            raise ValueError("unknown tool name")
        try:
            arguments = json.loads(function.get("arguments") or "")
        except json.JSONDecodeError as exc:
            raise ValueError("invalid argument JSON") from exc
        if not isinstance(arguments, dict) or "email" not in arguments:
            raise ValueError("invalid argument JSON")

        result = get_user_status(arguments["email"], users_client)
        tool_messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.get("id"),
                "content": json.dumps(result),
            }
        )

    follow_up = messages + [assistant_message] + tool_messages
    return chat_client.complete(follow_up).get("content")
