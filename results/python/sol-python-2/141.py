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

    if not isinstance(users, list) or any(
        not isinstance(user, dict)
        or not isinstance(user.get("name"), str)
        or not isinstance(user.get("email"), str)
        for user in users
    ):
        raise HttpError(502, "The upstream service returned an invalid user list.")

    return [{"name": user["name"], "email": user["email"]} for user in users]
