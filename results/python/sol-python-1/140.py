import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/todos", timeout=10
        )
        result.raise_for_status()
        todos = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch the to-do items.") from exc

    if not isinstance(todos, list) or any(
        not isinstance(item, dict) or not isinstance(item.get("completed"), bool)
        for item in todos
    ):
        raise HttpError(502, "The to-do service returned invalid data.")

    return {"completed_count": sum(item["completed"] for item in todos)}
