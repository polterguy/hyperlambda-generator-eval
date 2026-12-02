import requests
from runtime import HttpError, log


def handle(args, request, response):
    try:
        r = requests.get("https://jsonplaceholder.typicode.com/users", timeout=15)
        r.raise_for_status()
    except requests.RequestException as e:
        log("error", "failed to fetch users", error=str(e))
        raise HttpError(502, "Failed to fetch users from upstream service")

    try:
        users = r.json()
    except ValueError:
        raise HttpError(502, "Upstream service returned invalid JSON")

    return [{"name": user["name"], "email": user["email"]} for user in users]
