import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/users",
            timeout=15,
        )
        result.raise_for_status()
        users = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Failed to fetch users") from exc
    except ValueError as exc:
        raise HttpError(502, "Invalid response from users service") from exc

    if not isinstance(users, list):
        raise HttpError(502, "Invalid response from users service")

    return [{"name": user["name"], "email": user["email"]} for user in users]
