import requests

from runtime import HttpError, path, virtual, db_path, log

TODOS_URL = "https://jsonplaceholder.typicode.com/todos"


def handle(args, request, response):
    try:
        resp = requests.get(TODOS_URL, timeout=30)
        resp.raise_for_status()
        todos = resp.json()
    except requests.RequestException as exc:
        log("error", "failed to fetch todos", error=str(exc))
        raise HttpError(502, f"Failed to fetch to-do items: {exc}")
    except ValueError as exc:
        log("error", "invalid JSON in todos response", error=str(exc))
        raise HttpError(502, "The to-do service returned invalid JSON.")

    if not isinstance(todos, list):
        raise HttpError(502, "The to-do service returned an unexpected payload.")

    return [
        item["title"]
        for item in todos
        if isinstance(item, dict)
        and item.get("userId") == 1
        and item.get("completed") is False
        and isinstance(item.get("title"), str)
    ]
