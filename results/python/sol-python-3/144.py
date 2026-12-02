import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/todos", timeout=10
        )
        upstream.raise_for_status()
        todos = upstream.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch the to-do list.") from exc

    return [
        item["title"]
        for item in todos
        if item["userId"] == 1 and item["completed"] is False
    ]
