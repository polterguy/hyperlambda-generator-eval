import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/posts", timeout=10
        )
        upstream.raise_for_status()
        posts = upstream.json()
    except requests.RequestException:
        raise HttpError(502, "Could not fetch posts.") from None

    return [post["title"] for post in posts if post["userId"] == 2]
