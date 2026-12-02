import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/users", timeout=15
        )
        result.raise_for_status()
        users = result.json()
    except (requests.RequestException, ValueError):
        raise HttpError(502, "Unable to fetch users")

    if not isinstance(users, list):
        raise HttpError(502, "Invalid users response")

    for user in users:
        if isinstance(user, dict) and user.get("id") == 1:
            if "name" not in user:
                raise HttpError(502, "User name is missing")
            return {"name": user["name"]}

    raise HttpError(502, "User with id 1 was not found")
