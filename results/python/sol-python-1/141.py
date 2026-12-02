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
        raise HttpError(502, "Could not fetch users.") from exc

    if not isinstance(users, list):
        raise HttpError(502, "The user service returned an invalid response.")

    result = []
    for user in users:
        if not isinstance(user, dict) or not all(
            isinstance(user.get(key), str) for key in ("name", "email")
        ):
            raise HttpError(502, "The user service returned an invalid user.")
        result.append({"name": user["name"], "email": user["email"]})

    return result
