import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/users",
            timeout=15,
        )
        result.raise_for_status()
        users = result.json()
        if not isinstance(users, list):
            raise ValueError("Expected a JSON array")
        return [{"name": user["name"], "email": user["email"]} for user in users]
    except Exception as exc:
        log("error", "Failed to fetch users", error=str(exc))
        raise HttpError(502, "Failed to fetch users")
