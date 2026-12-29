"""HTTP client for a local Qdrant instance."""

import uuid

import requests

DEFAULT_QDRANT_URL = "http://localhost:6333"


def to_point_id(doc_id):
    """Return a Qdrant point id: unsigned integer or UUID string."""
    if isinstance(doc_id, int) and not isinstance(doc_id, bool):
        if doc_id < 0:
            raise ValueError("id must be an unsigned integer or UUID")
        return doc_id
    if isinstance(doc_id, str) and doc_id:
        if doc_id.isdigit():
            return int(doc_id)
        try:
            return str(uuid.UUID(doc_id))
        except ValueError:
            pass
    raise ValueError("id must be an unsigned integer or UUID")


class QdrantHttpClient:
    """Create collections, upsert points, and query vectors over Qdrant REST."""

    def __init__(self, base_url=DEFAULT_QDRANT_URL):
        """Create a session against the Qdrant HTTP API."""
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {"Content-Type": "application/json", "Accept": "application/json"}
        )

    def ensure_collection(self, name, vector_size):
        """Create the collection when it does not already exist."""
        if not name:
            raise ValueError("collection name is required")
        if not isinstance(vector_size, int) or vector_size < 1:
            raise ValueError("vector_size must be a positive integer")

        response = self.session.get(
            f"{self.base_url}/collections/{name}",
            timeout=10,
        )
        if response.status_code == 404:
            create_response = self.session.put(
                f"{self.base_url}/collections/{name}",
                json={"vectors": {"size": vector_size, "distance": "Cosine"}},
                timeout=10,
            )
            create_response.raise_for_status()
            return
        response.raise_for_status()
        existing_size = (
            response.json()
            .get("result", {})
            .get("config", {})
            .get("params", {})
            .get("vectors", {})
            .get("size")
        )
        if existing_size != vector_size:
            raise ValueError("collection vector size does not match")

    def upsert(self, name, points):
        """Insert or replace points in the named collection."""
        if not name:
            raise ValueError("collection name is required")
        if not isinstance(points, list) or not points:
            raise ValueError("points must be a non-empty list")

        response = self.session.put(
            f"{self.base_url}/collections/{name}/points",
            params={"wait": "true"},
            json={"points": points},
            timeout=30,
        )
        response.raise_for_status()
        return response

    def query(self, name, vector, limit=3):
        """Return nearest points with payload and score."""
        if not name:
            raise ValueError("collection name is required")
        if not isinstance(vector, list) or not vector:
            raise ValueError("vector must be a non-empty list")
        if not isinstance(limit, int) or limit < 1:
            raise ValueError("limit must be a positive integer")

        response = self.session.post(
            f"{self.base_url}/collections/{name}/points/query",
            json={"query": vector, "limit": limit, "with_payload": True},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()["result"]["points"]
