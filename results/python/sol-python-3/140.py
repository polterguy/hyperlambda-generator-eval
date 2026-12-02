import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/todos",
            timeout=10,
        )
        upstream.raise_for_status()
        todos = upstream.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch the to-do list.") from exc

    if not isinstance(todos, list) or any(
        not isinstance(item, dict) or not isinstance(item.get("completed"), bool)
        for item in todos
    ):
        raise HttpError(502, "The to-do service returned an invalid response.")

    return {"completed_count": sum(item["completed"] for item in todos)}
