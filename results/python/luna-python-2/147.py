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
    except requests.RequestException as exc:
        raise HttpError(502, "Failed to fetch posts") from exc
    except ValueError as exc:
        raise HttpError(502, "Invalid JSON response") from exc

    if not isinstance(posts, list):
        raise HttpError(502, "Invalid posts response")

    return [
        post["title"]
        for post in posts
        if isinstance(post, dict)
        and post.get("userId") == 2
        and isinstance(post.get("title"), str)
    ]
