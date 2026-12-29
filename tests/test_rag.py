# pylint: disable=missing-module-docstring
from unittest.mock import patch

import pytest

from client.rag import RagClient, build_prompt

DOCS = [
    {"id": "1", "text": "Refund policy updated in May 2024"},
    {"id": "2", "text": "How to reset a user password"},
]


def test_client_requires_api_key():
    with pytest.raises(ValueError, match="api_key is required"):
        RagClient("")


def test_client_requires_collection_name():
    with pytest.raises(ValueError, match="collection_name is required"):
        RagClient("test-key", collection_name="")


def test_index_embeds_docs_and_upserts_payloads():
    client = RagClient("test-key")

    with patch.object(
        client.embeddings, "embed", side_effect=[[0.1, 0.2], [0.3, 0.4]]
    ) as mock_embed, patch.object(
        client.qdrant, "ensure_collection"
    ) as mock_ensure, patch.object(client.qdrant, "upsert") as mock_upsert:
        client.index(DOCS)

    assert mock_embed.call_count == 2
    mock_ensure.assert_called_once_with("internal_docs", 2)
    mock_upsert.assert_called_once_with(
        "internal_docs",
        [
            {
                "id": 1,
                "vector": [0.1, 0.2],
                "payload": {"id": "1", "text": "Refund policy updated in May 2024"},
            },
            {
                "id": 2,
                "vector": [0.3, 0.4],
                "payload": {"id": "2", "text": "How to reset a user password"},
            },
        ],
    )


@pytest.mark.parametrize("docs", [[], None, "docs"])
def test_index_requires_a_non_empty_doc_list(docs):
    client = RagClient("test-key")

    with pytest.raises(ValueError, match="docs must be a non-empty list"):
        client.index(docs)


@pytest.mark.parametrize("doc", [{"id": "1"}, {"text": "hello"}, "doc"])
def test_index_requires_id_and_text(doc):
    client = RagClient("test-key")

    with pytest.raises(ValueError, match="each doc must include id and text"):
        client.index([doc])


def test_search_embeds_question_and_queries_qdrant():
    client = RagClient("test-key")
    matches = [{"id": 1, "score": 0.91, "payload": {"text": DOCS[0]["text"]}}]

    with patch.object(
        client.embeddings, "embed", return_value=[0.5, 0.6]
    ) as mock_embed, patch.object(
        client.qdrant, "query", return_value=matches
    ) as mock_query:
        result = client.search("refund policy", limit=2)

    assert result == matches
    mock_embed.assert_called_once_with("refund policy")
    mock_query.assert_called_once_with("internal_docs", [0.5, 0.6], limit=2)


@pytest.mark.parametrize("question", ["", None, 12])
def test_search_requires_a_non_empty_question(question):
    client = RagClient("test-key")

    with pytest.raises(ValueError, match="question must be a non-empty string"):
        client.search(question)


def test_ask_injects_retrieved_context_into_chat_messages():
    client = RagClient("test-key")
    matches = [
        {"payload": {"text": "Refund policy updated in May 2024"}},
        {"payload": {"text": "How to reset a user password"}},
    ]

    with patch.object(client, "search", return_value=matches) as mock_search, patch.object(
        client.chat_client, "chat", return_value="Refunds changed in May 2024."
    ) as mock_chat:
        answer = client.ask("What is the refund policy?", limit=2)

    assert answer == "Refunds changed in May 2024."
    mock_search.assert_called_once_with("What is the refund policy?", limit=2)
    mock_chat.assert_called_once_with(
        [
            {
                "role": "system",
                "content": (
                    "Use the following documents to answer the question.\n"
                    "Refund policy updated in May 2024\n"
                    "How to reset a user password"
                ),
            },
            {"role": "user", "content": "What is the refund policy?"},
        ]
    )


def test_ask_skips_matches_without_payload_text():
    client = RagClient("test-key")
    matches = [{"payload": {}}, {"score": 0.1}]

    with patch.object(client, "search", return_value=matches), patch.object(
        client.chat_client, "chat", return_value="I do not know."
    ) as mock_chat:
        client.ask("unknown topic")

    mock_chat.assert_called_once_with(
        [
            {
                "role": "system",
                "content": (
                    "Use the following documents to answer the question.\n"
                    "No documents found."
                ),
            },
            {"role": "user", "content": "unknown topic"},
        ]
    )


def test_build_prompt_joins_retrieved_texts_with_blank_lines():
    retrieved_docs = [
        {"payload": {"text": "Refund policy updated in May 2024"}},
        {"payload": {"text": "How to reset a user password"}},
    ]

    prompt = build_prompt("What is the refund policy?", retrieved_docs)

    assert "Refund policy updated in May 2024\n\nHow to reset a user password" in prompt
    assert "Question:\nWhat is the refund policy?" in prompt
    assert "Answer only from the context." in prompt
    assert "If the context does not contain the answer, say you do not know." in prompt


def test_build_prompt_skips_matches_without_payload_text():
    retrieved_docs = [
        {"payload": {"text": "Refund policy updated in May 2024"}},
        {"payload": {}},
        {"score": 0.1},
        {"payload": {"text": ""}},
    ]

    prompt = build_prompt("refund policy", retrieved_docs)

    assert "Refund policy updated in May 2024" in prompt
    assert "No documents found." not in prompt
    assert prompt.count("Refund policy updated in May 2024") == 1


def test_build_prompt_truncates_context_over_token_budget():
    retrieved_docs = [{"payload": {"text": "refund policy " * 4000}}]

    prompt = build_prompt("refund policy", retrieved_docs)

    assert "refund policy" in prompt
    assert ("refund policy " * 4000) not in prompt


def test_build_prompt_uses_fallback_when_no_documents_match():
    prompt = build_prompt("unknown topic", [])

    assert "Context:\nNo documents found." in prompt
    assert "Question:\nunknown topic" in prompt


def test_ask_uses_fallback_context_when_no_documents_match():
    client = RagClient("test-key")

    with patch.object(client, "search", return_value=[]), patch.object(
        client.chat_client, "chat", return_value="I do not know."
    ) as mock_chat:
        answer = client.ask("unknown topic")

    assert answer == "I do not know."
    mock_chat.assert_called_once_with(
        [
            {
                "role": "system",
                "content": (
                    "Use the following documents to answer the question.\n"
                    "No documents found."
                ),
            },
            {"role": "user", "content": "unknown topic"},
        ]
    )
