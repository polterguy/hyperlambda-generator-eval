import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/todos",
            timeout=15,
        )
        result.raise_for_status()
        todos = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Failed to fetch to-do items") from exc
    except ValueError as exc:
        raise HttpError(502, "Invalid response from to-do service") from exc

    if not isinstance(todos, list):
        raise HttpError(502, "Invalid response from to-do service")

    return [
        item["title"]
        for item in todos
        if isinstance(item, dict)
        and item.get("userId") == 1
        and item.get("completed") is False
        and isinstance(item.get("title"), str)
    ]
