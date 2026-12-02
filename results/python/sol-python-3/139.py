import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/posts", timeout=10
        )
        upstream.raise_for_status()
        posts = upstream.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch posts.") from exc

    if not isinstance(posts, list) or any(
        not isinstance(post, dict) or type(post.get("userId")) is not int
        for post in posts
    ):
        raise HttpError(502, "Unexpected posts response.")

    return {"count": sum(post["userId"] == 1 for post in posts)}
