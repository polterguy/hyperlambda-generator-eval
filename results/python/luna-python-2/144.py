from runtime import HttpError
import requests


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/todos",
            timeout=15,
        )
        result.raise_for_status()
        todos = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Unable to fetch to-do items") from exc
    except ValueError as exc:
        raise HttpError(502, "Invalid JSON response") from exc

    if not isinstance(todos, list):
        raise HttpError(502, "Invalid to-do items response")

    return [
        item["title"]
        for item in todos
        if isinstance(item, dict)
        and item.get("userId") == 1
        and item.get("completed") is False
        and isinstance(item.get("title"), str)
    ]
