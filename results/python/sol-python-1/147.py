import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/posts", timeout=10
        )
        result.raise_for_status()
        posts = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch posts.") from exc

    return [post["title"] for post in posts if post["userId"] == 2]
