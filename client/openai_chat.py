"""Client for OpenAI chat completions."""

import requests

from client.openai_debug import log_openai_call, post_openai

OPENAI_CHAT_COMPLETIONS_URL = "https://api.openai.com/v1/chat/completions"


class OpenAIChatClient:
    """Send chat messages to the OpenAI Chat Completions API."""

    def __init__(self, api_key, model="gpt-4o-mini"):
        """Create a client using an API key and optional model override."""
        if not api_key:
            raise ValueError("api_key is required")
        self.model = model
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )

    def complete(self, messages, tools=None):
        """Return the assistant message for a non-empty message list."""
        if not isinstance(messages, list) or not messages:
            raise ValueError("messages must be a non-empty list")

        payload = {"model": self.model, "messages": messages}
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        response = post_openai(
            self.session,
            OPENAI_CHAT_COMPLETIONS_URL,
            payload,
        )
        message = response.json()["choices"][0]["message"]
        log_openai_call("chat", self.model, payload, message)
        return message

    def chat(self, messages):
        """Return the assistant's text response for a non-empty message list."""
        return self.complete(messages)["content"]
