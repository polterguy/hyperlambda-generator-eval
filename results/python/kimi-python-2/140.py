import requests

from runtime import HttpError, log

TODOS_URL = "https://jsonplaceholder.typicode.com/todos"


def handle(args, request, response):
    try:
        resp = requests.get(TODOS_URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch todos", error=str(exc))
        raise HttpError(502, "Failed to fetch to-do items from upstream service")

    try:
        todos = resp.json()
    except ValueError:
        log("error", "upstream response was not valid JSON")
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(todos, list):
        raise HttpError(502, "Upstream service did not return a JSON array")

    completed_count = sum(
        1 for item in todos
        if isinstance(item, dict) and item.get("completed") is True
    )

    log("info", "counted completed todos", completed_count=completed_count, total=len(todos))

    return {"completed_count": completed_count}
