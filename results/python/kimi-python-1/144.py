import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        resp = requests.get("https://jsonplaceholder.typicode.com/todos", timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch todos", error=str(exc))
        raise HttpError(502, f"Failed to fetch to-do items: {exc}")

    try:
        todos = resp.json()
    except ValueError:
        log("error", "invalid JSON from upstream")
        raise HttpError(502, "Upstream service did not return valid JSON.")

    if not isinstance(todos, list):
        raise HttpError(502, "Unexpected response format from upstream service.")

    return [
        item["title"]
        for item in todos
        if item.get("userId") == 1 and item.get("completed") is False
    ]
