"""HTTP client for REST APIs that expose a /users resource."""
import requests


class APIClient:
    """GET /users and /users/{id} via a persistent requests session."""

    def __init__(self, base_url, api_key=None):
        """Create a session against base_url; optional bearer api_key."""
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {"Content-Type": "application/json", "Accept": "application/json"}
        )
        if api_key:
            self.session.headers.update({"Authorization": f"Bearer {api_key}"})

    def get_all_users(self):
        """GET /users and raise for non-success status codes."""
        response = self.session.get(f"{self.base_url}/users", timeout=10)
        response.raise_for_status()
        return response

    def get_user_by_id(self, user_id):
        """GET /users/{user_id} and return the raw response."""
        response = self.session.get(f"{self.base_url}/users/{user_id}", timeout=10)
        return response
