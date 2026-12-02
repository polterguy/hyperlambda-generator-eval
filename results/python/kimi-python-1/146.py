import requests

from runtime import HttpError, path, virtual, db_path, log

USERS_URL = "https://jsonplaceholder.typicode.com/users"


def handle(args, request, response):
    try:
        resp = requests.get(USERS_URL, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch users", error=str(exc))
        raise HttpError(502, "failed to fetch users from upstream service")

    try:
        users = resp.json()
    except ValueError:
        log("error", "upstream did not return valid JSON")
        raise HttpError(502, "upstream service returned invalid JSON")

    if not isinstance(users, list):
        log("error", "upstream response is not a JSON array")
        raise HttpError(502, "upstream service returned unexpected data")

    for user in users:
        if isinstance(user, dict) and user.get("id") == 1:
            name = user.get("name")
            if name is None:
                break
            return {"name": name}

    raise HttpError(404, "user with id 1 not found")
