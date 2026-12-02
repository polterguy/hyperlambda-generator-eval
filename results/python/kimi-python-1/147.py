import requests

from runtime import HttpError

POSTS_URL = "https://jsonplaceholder.typicode.com/posts"


def handle(args, request, response):
    try:
        resp = requests.get(POSTS_URL, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch posts", error=str(exc))
        raise HttpError(502, "Failed to fetch posts from upstream service")

    try:
        posts = resp.json()
    except ValueError:
        log("error", "upstream returned invalid JSON")
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(posts, list):
        log("error", "upstream returned unexpected payload")
        raise HttpError(502, "Upstream service returned an unexpected payload")

    return [
        post["title"]
        for post in posts
        if isinstance(post, dict)
        and post.get("userId") == 2
        and isinstance(post.get("title"), str)
    ]
