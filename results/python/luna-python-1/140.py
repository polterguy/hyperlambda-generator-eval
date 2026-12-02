import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/todos",
            timeout=15,
        )
        result.raise_for_status()
        items = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Failed to fetch to-do items") from exc

    if not isinstance(items, list):
        raise HttpError(502, "Unexpected response from to-do service")

    return {"completed_count": sum(
        1 for item in items
        if isinstance(item, dict) and item.get("completed") is True
    )}
