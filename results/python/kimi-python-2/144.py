import requests

from runtime import HttpError, log

TODOS_URL = "https://jsonplaceholder.typicode.com/todos"


def handle(args, request, response):
    try:
        resp = requests.get(TODOS_URL, timeout=15)
        resp.raise_for_status()
        todos = resp.json()
    except requests.RequestException as exc:
        log("error", "Failed to fetch to-do items", url=TODOS_URL, error=str(exc))
        raise HttpError(502, "Failed to fetch to-do items from upstream service")
    except ValueError as exc:
        log("error", "Upstream returned invalid JSON", url=TODOS_URL, error=str(exc))
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(todos, list):
        log("error", "Upstream JSON is not an array", url=TODOS_URL)
        raise HttpError(502, "Upstream service returned unexpected data")

    return [
        item["title"]
        for item in todos
        if isinstance(item, dict)
        and item.get("userId") == 1
        and item.get("completed") is False
        and isinstance(item.get("title"), str)
    ]
