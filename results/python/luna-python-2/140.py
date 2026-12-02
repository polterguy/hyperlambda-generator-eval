from runtime import HttpError, path, virtual, db_path, log
import requests


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/todos",
            timeout=15,
        )
        result.raise_for_status()
        todos = result.json()
    except (requests.RequestException, ValueError) as exc:
        log("error", "Failed to fetch to-do items", error=str(exc))
        raise HttpError(502, "Could not fetch to-do items")

    if not isinstance(todos, list):
        raise HttpError(502, "Unexpected response from to-do service")

    return {"completed_count": sum(
        1 for item in todos
        if isinstance(item, dict) and item.get("completed") is True
    )}
