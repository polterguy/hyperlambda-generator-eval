import requests

from runtime import HttpError, path, virtual, db_path, log

TODOS_URL = "https://jsonplaceholder.typicode.com/todos"


def handle(args, request, response):
    try:
        http_response = requests.get(TODOS_URL, timeout=30)
        http_response.raise_for_status()
        todos = http_response.json()
    except requests.RequestException as exc:
        log("error", "failed to fetch to-do items", error=str(exc))
        raise HttpError(502, "failed to fetch to-do items from upstream service")
    except ValueError:
        log("error", "upstream service returned invalid JSON")
        raise HttpError(502, "upstream service returned invalid JSON")

    if not isinstance(todos, list):
        log("error", "upstream service did not return a JSON array")
        raise HttpError(502, "upstream service did not return a JSON array")

    completed_count = sum(1 for item in todos if item.get("completed") is True)

    log("info", "counted completed to-do items", completed_count=completed_count)

    return {"completed_count": completed_count}
