# pylint: disable=missing-module-docstring,redefined-outer-name
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from client.rag import build_prompt
from client.rag_api import app, load_clients

MATCHES = [
    {"payload": {"text": "Refund policy updated in May 2024"}},
]


@pytest.fixture
def api_client(monkeypatch):
    """Start the API with a dummy OpenAI key."""
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("QDRANT_URL", raising=False)
    with TestClient(app) as client:
        yield client


def test_ask_searches_builds_prompt_and_returns_answer(api_client):
    question = "What changed in the refund policy?"
    expected_prompt = build_prompt(question, MATCHES)

    with patch.object(app.state.rag, "search", return_value=MATCHES) as mock_search, patch.object(
        app.state.chat_client,
        "chat",
        return_value="Refunds changed in May 2024.",
    ) as mock_chat:
        response = api_client.post("/ask", json={"question": question})

    assert response.status_code == 200
    assert response.json() == {"answer": "Refunds changed in May 2024."}
    mock_search.assert_called_once_with(question)
    mock_chat.assert_called_once_with(
        [{"role": "user", "content": expected_prompt}]
    )


@pytest.mark.parametrize("payload", [{}, {"question": ""}, {"question": None}])
def test_ask_requires_a_non_empty_question(api_client, payload):
    response = api_client.post("/ask", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "question is required"


def test_ask_rejects_invalid_json(api_client):
    response = api_client.post(
        "/ask",
        content="not-json",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "question is required"


def test_startup_requires_openai_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(ValueError, match="OPENAI_API_KEY is required"):
        load_clients()

    with pytest.raises(ValueError, match="OPENAI_API_KEY is required"), TestClient(app):
        pass
