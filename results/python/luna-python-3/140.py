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
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch to-do items") from exc

    if not isinstance(todos, list):
        raise HttpError(502, "Unexpected to-do response")

    return {"completed_count": sum(
        1 for todo in todos
        if isinstance(todo, dict) and todo.get("completed") is True
    )}
