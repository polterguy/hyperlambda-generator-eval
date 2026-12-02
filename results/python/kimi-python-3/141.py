import requests

from runtime import HttpError, log

USERS_URL = "https://jsonplaceholder.typicode.com/users"


def handle(args, request, response):
    try:
        res = requests.get(USERS_URL, timeout=15)
    except requests.RequestException as exc:
        log("error", "failed to fetch users", error=str(exc))
        raise HttpError(502, "Failed to fetch users from upstream service")

    if res.status_code != 200:
        log("error", "upstream returned non-200", status=res.status_code)
        raise HttpError(502, "Upstream service returned status %d" % res.status_code)

    try:
        users = res.json()
    except ValueError:
        log("error", "upstream returned invalid JSON")
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(users, list):
        log("error", "upstream JSON is not an array")
        raise HttpError(502, "Upstream service returned unexpected data")

    result = []
    for user in users:
        if not isinstance(user, dict) or "name" not in user or "email" not in user:
            log("error", "user object missing required fields", user=user)
            raise HttpError(502, "Upstream service returned malformed user data")
        result.append({"name": user["name"], "email": user["email"]})

    return result
