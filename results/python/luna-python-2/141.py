from runtime import HttpError, path, virtual, db_path, log
import requests


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/users",
            timeout=15,
        )
        result.raise_for_status()
        users = result.json()
        return [{"name": user["name"], "email": user["email"]} for user in users]
    except requests.RequestException as exc:
        raise HttpError(502, "Failed to fetch users") from exc
    except (ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "Invalid users response") from exc
