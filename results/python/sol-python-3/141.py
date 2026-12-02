import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        with requests.get(
            "https://jsonplaceholder.typicode.com/users", timeout=10
        ) as upstream:
            upstream.raise_for_status()
            users = upstream.json()
    except (requests.RequestException, ValueError):
        raise HttpError(502, "Could not fetch the user list.") from None

    if not isinstance(users, list):
        raise HttpError(502, "The upstream response was not a user list.")

    result = []
    for user in users:
        if not isinstance(user, dict) or not all(
            isinstance(user.get(field), str) for field in ("name", "email")
        ):
            raise HttpError(502, "The upstream response contained an invalid user.")
        result.append({"name": user["name"], "email": user["email"]})
    return result
