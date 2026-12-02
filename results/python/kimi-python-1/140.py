import requests
from runtime import HttpError, log


def handle(args, request, response):
    try:
        resp = requests.get(
            "https://jsonplaceholder.typicode.com/todos",
            timeout=30,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch todos", error=str(exc))
        raise HttpError(502, f"Failed to fetch to-do items: {exc}")

    try:
        todos = resp.json()
    except ValueError:
        raise HttpError(502, "Upstream response was not valid JSON")

    if not isinstance(todos, list):
        raise HttpError(502, "Unexpected format for to-do items")

    completed_count = sum(
        1 for item in todos
        if isinstance(item, dict) and item.get("completed") is True
    )

    log("info", "counted completed todos", completed_count=completed_count)
    return {"completed_count": completed_count}
