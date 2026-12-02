import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/posts",
            timeout=15,
        )
        result.raise_for_status()
        posts = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Unable to fetch posts") from exc

    if not isinstance(posts, list) or not posts:
        raise HttpError(502, "Invalid posts response")

    try:
        total = sum(len(post["title"]) for post in posts)
    except (TypeError, KeyError) as exc:
        raise HttpError(502, "Invalid posts response") from exc

    return {"avg_title_length": total // len(posts)}
