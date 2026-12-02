import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/posts", timeout=10
        )
        upstream.raise_for_status()
        posts = upstream.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch posts.") from exc

    if not isinstance(posts, list) or not posts:
        raise HttpError(502, "Expected a non-empty array of posts.")

    total_length = 0
    for post in posts:
        if not isinstance(post, dict) or not isinstance(post.get("title"), str):
            raise HttpError(502, "Every post must have a string title.")
        total_length += len(post["title"])

    return {"avg_title_length": total_length // len(posts)}
