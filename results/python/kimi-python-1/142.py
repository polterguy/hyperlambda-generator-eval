import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        r = requests.get(
            "https://jsonplaceholder.typicode.com/comments",
            headers={"Accept": "application/json"},
            timeout=30,
        )
        r.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"failed to fetch comments: {exc}")

    try:
        comments = r.json()
    except ValueError:
        raise HttpError(502, "upstream response was not valid JSON")

    count = sum(1 for c in comments if isinstance(c, dict) and c.get("postId") == 1)

    return {"count": count}
