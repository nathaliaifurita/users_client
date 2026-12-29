# pylint: disable=missing-module-docstring
from unittest.mock import Mock, patch

import pytest
import requests

from client.qdrant_http import DEFAULT_QDRANT_URL, QdrantHttpClient, to_point_id


def test_client_defaults_to_localhost_and_strips_slash():
    client = QdrantHttpClient("http://localhost:6333/")

    assert client.base_url == DEFAULT_QDRANT_URL
    assert client.session.headers["Content-Type"] == "application/json"
    assert client.session.headers["Accept"] == "application/json"


@pytest.mark.parametrize(
    ("doc_id", "expected"),
    [
        (1, 1),
        ("1", 1),
        ("76874cce-1fb9-4e16-9b0b-f085ac06ed6f", "76874cce-1fb9-4e16-9b0b-f085ac06ed6f"),
    ],
)
def test_to_point_id_accepts_unsigned_integers_and_uuids(doc_id, expected):
    assert to_point_id(doc_id) == expected


@pytest.mark.parametrize("doc_id", [-1, "-1", True, "", "refund", None])
def test_to_point_id_rejects_invalid_ids(doc_id):
    with pytest.raises(ValueError, match="id must be an unsigned integer or UUID"):
        to_point_id(doc_id)


def test_ensure_collection_skips_create_when_collection_exists():
    client = QdrantHttpClient()
    response = Mock(status_code=200)
    response.json.return_value = {
        "result": {"config": {"params": {"vectors": {"size": 1536}}}}
    }

    with patch.object(client.session, "get", return_value=response) as mock_get, patch.object(
        client.session, "put"
    ) as mock_put:
        client.ensure_collection("internal_docs", 1536)

    mock_get.assert_called_once_with(
        "http://localhost:6333/collections/internal_docs",
        timeout=10,
    )
    mock_put.assert_not_called()
    response.raise_for_status.assert_called_once_with()


def test_ensure_collection_rejects_vector_size_mismatch():
    client = QdrantHttpClient()
    response = Mock(status_code=200)
    response.json.return_value = {
        "result": {"config": {"params": {"vectors": {"size": 384}}}}
    }

    with patch.object(client.session, "get", return_value=response), pytest.raises(
        ValueError, match="collection vector size does not match"
    ):
        client.ensure_collection("internal_docs", 1536)


def test_ensure_collection_creates_collection_on_404():
    client = QdrantHttpClient()
    missing = Mock(status_code=404)
    created = Mock()

    with patch.object(client.session, "get", return_value=missing), patch.object(
        client.session, "put", return_value=created
    ) as mock_put:
        client.ensure_collection("internal_docs", 1536)

    mock_put.assert_called_once_with(
        "http://localhost:6333/collections/internal_docs",
        json={"vectors": {"size": 1536, "distance": "Cosine"}},
        timeout=10,
    )
    created.raise_for_status.assert_called_once_with()


def test_ensure_collection_raises_for_unexpected_get_status():
    client = QdrantHttpClient()
    response = Mock(status_code=500)
    response.raise_for_status.side_effect = requests.HTTPError("500 Server Error")

    with patch.object(
        client.session, "get", return_value=response
    ), pytest.raises(requests.HTTPError, match="500 Server Error"):
        client.ensure_collection("internal_docs", 1536)


@pytest.mark.parametrize("name", ["", None])
def test_ensure_collection_requires_name(name):
    client = QdrantHttpClient()

    with pytest.raises(ValueError, match="collection name is required"):
        client.ensure_collection(name, 1536)


@pytest.mark.parametrize("vector_size", [0, -1, "1536"])
def test_ensure_collection_requires_positive_vector_size(vector_size):
    client = QdrantHttpClient()

    with pytest.raises(ValueError, match="vector_size must be a positive integer"):
        client.ensure_collection("internal_docs", vector_size)


def test_upsert_puts_points_and_waits():
    client = QdrantHttpClient()
    response = Mock()
    points = [{"id": 1, "vector": [0.1, 0.2], "payload": {"id": "1", "text": "doc"}}]

    with patch.object(client.session, "put", return_value=response) as mock_put:
        result = client.upsert("internal_docs", points)

    assert result is response
    mock_put.assert_called_once_with(
        "http://localhost:6333/collections/internal_docs/points",
        params={"wait": "true"},
        json={"points": points},
        timeout=30,
    )
    response.raise_for_status.assert_called_once_with()


@pytest.mark.parametrize("points", [[], None, "points"])
def test_upsert_requires_a_non_empty_point_list(points):
    client = QdrantHttpClient()

    with pytest.raises(ValueError, match="points must be a non-empty list"):
        client.upsert("internal_docs", points)


def test_upsert_requires_collection_name():
    client = QdrantHttpClient()

    with pytest.raises(ValueError, match="collection name is required"):
        client.upsert("", [{"id": 1}])


def test_upsert_raises_for_unsuccessful_api_response():
    client = QdrantHttpClient()
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("400 Bad Request")

    with patch.object(
        client.session, "put", return_value=response
    ), pytest.raises(requests.HTTPError, match="400 Bad Request"):
        client.upsert("internal_docs", [{"id": 1, "vector": [0.1]}])


def test_query_posts_vector_and_returns_points():
    client = QdrantHttpClient()
    response = Mock()
    points = [{"id": 1, "score": 0.9, "payload": {"text": "Refund policy"}}]
    response.json.return_value = {"result": {"points": points}}

    with patch.object(client.session, "post", return_value=response) as mock_post:
        result = client.query("internal_docs", [0.1, 0.2], limit=2)

    assert result == points
    mock_post.assert_called_once_with(
        "http://localhost:6333/collections/internal_docs/points/query",
        json={"query": [0.1, 0.2], "limit": 2, "with_payload": True},
        timeout=30,
    )
    response.raise_for_status.assert_called_once_with()


def test_query_requires_collection_name():
    client = QdrantHttpClient()

    with pytest.raises(ValueError, match="collection name is required"):
        client.query("", [0.1])


@pytest.mark.parametrize("vector", [[], None, "vector"])
def test_query_requires_a_non_empty_vector(vector):
    client = QdrantHttpClient()

    with pytest.raises(ValueError, match="vector must be a non-empty list"):
        client.query("internal_docs", vector)


@pytest.mark.parametrize("limit", [0, -1, "3"])
def test_query_requires_positive_limit(limit):
    client = QdrantHttpClient()

    with pytest.raises(ValueError, match="limit must be a positive integer"):
        client.query("internal_docs", [0.1], limit=limit)


def test_query_raises_for_unsuccessful_api_response():
    client = QdrantHttpClient()
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")

    with patch.object(
        client.session, "post", return_value=response
    ), pytest.raises(requests.HTTPError, match="404 Not Found"):
        client.query("internal_docs", [0.1])
