import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/users", timeout=10
        )
        upstream.raise_for_status()
        users = upstream.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the user list.") from exc

    if not isinstance(users, list):
        raise HttpError(502, "The upstream response was not a user list.")

    for user in users:
        if isinstance(user, dict) and type(user.get("id")) is int and user["id"] == 1:
            name = user.get("name")
            if not isinstance(name, str):
                raise HttpError(502, "The upstream user has no valid name.")
            return {"name": name}

    raise HttpError(404, "User with ID 1 was not found.")
