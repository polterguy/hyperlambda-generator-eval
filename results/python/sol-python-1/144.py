import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/todos", timeout=10
        )
        upstream.raise_for_status()
        items = upstream.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the to-do items.") from exc

    return [
        item["title"]
        for item in items
        if item["userId"] == 1 and item["completed"] is False
    ]
