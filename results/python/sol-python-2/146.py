import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/users", timeout=10
        )
        upstream.raise_for_status()
        users = upstream.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch users.") from exc

    if not isinstance(users, list):
        raise HttpError(502, "Expected an array of users.")

    for user in users:
        if isinstance(user, dict) and type(user.get("id")) is int and user["id"] == 1:
            name = user.get("name")
            if not isinstance(name, str):
                raise HttpError(502, "User 1 has no valid name.")
            return {"name": name}

    raise HttpError(404, "User 1 was not found.")
