import requests
from runtime import HttpError, log

USERS_URL = "https://jsonplaceholder.typicode.com/users"


def handle(args, request, response):
    try:
        resp = requests.get(USERS_URL, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch users", error=str(exc))
        raise HttpError(502, f"Failed to fetch users: {exc}")

    try:
        users = resp.json()
    except ValueError:
        log("error", "response was not valid JSON")
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(users, list):
        raise HttpError(502, "Upstream service returned unexpected data")

    return [{"name": user.get("name"), "email": user.get("email")} for user in users]
