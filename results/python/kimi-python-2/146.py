import requests

from runtime import HttpError

USERS_URL = "https://jsonplaceholder.typicode.com/users"


def handle(args, request, response):
    try:
        resp = requests.get(USERS_URL, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch users: {exc}")

    try:
        users = resp.json()
    except ValueError:
        raise HttpError(502, "The users service did not return valid JSON")

    for user in users:
        if user.get("id") == 1:
            return {"name": user.get("name")}

    raise HttpError(404, "No user with id 1 was found")
