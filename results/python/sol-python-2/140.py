import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/todos",
            timeout=10,
        )
        upstream.raise_for_status()
        items = upstream.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch the to-do items.") from exc

    if not isinstance(items, list) or any(
        not isinstance(item, dict) or not isinstance(item.get("completed"), bool)
        for item in items
    ):
        raise HttpError(502, "The to-do service returned an invalid response.")

    return {"completed_count": sum(item["completed"] is True for item in items)}
