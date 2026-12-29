"""Retrieve Qdrant documents and answer with OpenAI chat."""

import logging

from client.openai_chat import OpenAIChatClient
from client.openai_debug import truncate_to_token_budget
from client.openai_embeddings import DEFAULT_VECTOR_SIZE, OpenAIEmbeddingsClient
from client.qdrant_http import DEFAULT_QDRANT_URL, QdrantHttpClient, to_point_id

DEFAULT_COLLECTION_NAME = "internal_docs"
DEFAULT_CONTEXT_TOKEN_BUDGET = 1500
LOGGER = logging.getLogger(__name__)


def build_prompt(user_input, retrieved_docs):
    """Combine retrieved document texts with the user question into one prompt."""
    context_lines = []
    for match in retrieved_docs:
        payload = match.get("payload") or {}
        text = payload.get("text")
        if text:
            context_lines.append(text)
    doc_text = "\n\n".join(context_lines) if context_lines else "No documents found."
    doc_text = truncate_to_token_budget(
        doc_text,
        "gpt-4o-mini",
        DEFAULT_CONTEXT_TOKEN_BUDGET,
    )
    return (
        "You're an expert assistant trained on internal company documents.\n"
        "\n"
        "Answer only from the context. If the context does not contain the "
        "answer, say you do not know.\n"
        "\n"
        "Context:\n"
        f"{doc_text}\n"
        "\n"
        "Question:\n"
        f"{user_input}\n"
        "\n"
        "Answer in a clear, concise manner."
    )


class RagClient:
    """Index documents, search Qdrant, and answer questions with retrieved context."""

    def __init__(
        self,
        api_key,
        qdrant_url=DEFAULT_QDRANT_URL,
        collection_name=DEFAULT_COLLECTION_NAME,
        chat_model="gpt-4o-mini",
    ):
        """Create embeddings, Qdrant, and chat clients from the given config."""
        if not collection_name:
            raise ValueError("collection_name is required")
        self.collection_name = collection_name
        self.embeddings = OpenAIEmbeddingsClient(api_key)
        self.qdrant = QdrantHttpClient(qdrant_url)
        self.chat_client = OpenAIChatClient(api_key, model=chat_model)

    def index(self, docs):
        """Embed and upsert caller-provided documents into Qdrant."""
        if not isinstance(docs, list) or not docs:
            raise ValueError("docs must be a non-empty list")

        points = []
        vector_size = DEFAULT_VECTOR_SIZE
        for doc in docs:
            if not isinstance(doc, dict) or "id" not in doc or "text" not in doc:
                raise ValueError("each doc must include id and text")
            vector = self.embeddings.embed(doc["text"])
            vector_size = len(vector)
            points.append(
                {
                    "id": to_point_id(doc["id"]),
                    "vector": vector,
                    "payload": {"id": doc["id"], "text": doc["text"]},
                }
            )

        self.qdrant.ensure_collection(self.collection_name, vector_size)
        self.qdrant.upsert(self.collection_name, points)

    def search(self, question, limit=3):
        """Return the nearest indexed documents for a question."""
        if not isinstance(question, str) or not question:
            raise ValueError("question must be a non-empty string")

        vector = self.embeddings.embed(question)
        matches = self.qdrant.query(self.collection_name, vector, limit=limit)
        LOGGER.info("RAG search question=%s docs=%s", question, matches)
        return matches

    def ask(self, question, limit=3):
        """Answer a question using documents retrieved from Qdrant."""
        matches = self.search(question, limit=limit)
        context_lines = []
        for match in matches:
            payload = match.get("payload") or {}
            text = payload.get("text")
            if text:
                context_lines.append(text)
        context = "\n".join(context_lines) if context_lines else "No documents found."
        return self.chat_client.chat(
            [
                {
                    "role": "system",
                    "content": (
                        "Use the following documents to answer the question.\n"
                        f"{context}"
                    ),
                },
                {"role": "user", "content": question},
            ]
        )
