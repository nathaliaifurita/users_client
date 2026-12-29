"""Client for OpenAI embeddings."""
# pylint: disable=duplicate-code

import requests

OPENAI_EMBEDDINGS_URL = "https://api.openai.com/v1/embeddings"
DEFAULT_EMBEDDING_MODEL = "text-embedding-3-small"
DEFAULT_VECTOR_SIZE = 1536


class OpenAIEmbeddingsClient:  # pylint: disable=too-few-public-methods
    """Create embedding vectors with the OpenAI Embeddings API."""

    def __init__(self, api_key, model=DEFAULT_EMBEDDING_MODEL):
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

    def embed(self, text):
        """Return the embedding vector for a non-empty text string."""
        if not isinstance(text, str) or not text:
            raise ValueError("text must be a non-empty string")

        response = self.session.post(
            OPENAI_EMBEDDINGS_URL,
            json={"model": self.model, "input": text},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()["data"][0]["embedding"]
