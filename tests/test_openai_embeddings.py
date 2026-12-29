# pylint: disable=missing-module-docstring,duplicate-code
from unittest.mock import Mock, patch

import pytest
import requests

from client.openai_embeddings import (
    DEFAULT_EMBEDDING_MODEL,
    OPENAI_EMBEDDINGS_URL,
    OpenAIEmbeddingsClient,
)


def test_client_sets_auth_headers_and_default_model():
    client = OpenAIEmbeddingsClient("test-key")

    assert client.model == DEFAULT_EMBEDDING_MODEL
    assert client.session.headers["Authorization"] == "Bearer test-key"
    assert client.session.headers["Content-Type"] == "application/json"
    assert client.session.headers["Accept"] == "application/json"


def test_client_accepts_model_override():
    client = OpenAIEmbeddingsClient("test-key", model="text-embedding-3-large")

    assert client.model == "text-embedding-3-large"


def test_client_requires_api_key():
    with pytest.raises(ValueError, match="api_key is required"):
        OpenAIEmbeddingsClient("")


@pytest.mark.parametrize("text", ["", None, 12])
def test_embed_requires_a_non_empty_string(text):
    client = OpenAIEmbeddingsClient("test-key")

    with pytest.raises(ValueError, match="text must be a non-empty string"):
        client.embed(text)


def test_embed_posts_text_and_returns_vector():
    client = OpenAIEmbeddingsClient("test-key")
    response = Mock()
    response.json.return_value = {"data": [{"embedding": [0.1, 0.2, 0.3]}]}

    with patch.object(client.session, "post", return_value=response) as mock_post:
        result = client.embed("Refund policy updated in May 2024")

    assert result == [0.1, 0.2, 0.3]
    mock_post.assert_called_once_with(
        OPENAI_EMBEDDINGS_URL,
        json={
            "model": DEFAULT_EMBEDDING_MODEL,
            "input": "Refund policy updated in May 2024",
        },
        timeout=30,
    )
    response.raise_for_status.assert_called_once_with()


def test_embed_raises_for_unsuccessful_api_response():
    client = OpenAIEmbeddingsClient("test-key")
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("401 Unauthorized")

    with patch.object(
        client.session, "post", return_value=response
    ), pytest.raises(requests.HTTPError, match="401 Unauthorized"):
        client.embed("hello")
