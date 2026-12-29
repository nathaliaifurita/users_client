"""Look up whether a users-API email belongs to an active user."""

GET_USER_STATUS_TOOL = {
    "type": "function",
    "function": {
        "name": "get_user_status",
        "description": "Check if a user is active",
        "parameters": {
            "type": "object",
            "properties": {"email": {"type": "string"}},
            "required": ["email"],
        },
    },
}


def get_user_status(email, users_client):
    """Return active when the users API has this email, otherwise inactive."""
    if not isinstance(email, str) or not email:
        raise ValueError("email must be a non-empty string")

    users = users_client.get_all_users().json()
    target = email.lower()
    for user in users:
        user_email = user.get("email")
        if isinstance(user_email, str) and user_email.lower() == target:
            return {"status": "active"}
    return {"status": "inactive"}
