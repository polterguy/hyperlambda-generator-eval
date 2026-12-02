import requests

from runtime import HttpError

POSTS_URL = "https://jsonplaceholder.typicode.com/posts"


def handle(args, request, response):
    try:
        resp = requests.get(POSTS_URL, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"failed to fetch posts: {exc}")

    try:
        posts = resp.json()
    except ValueError:
        raise HttpError(502, "upstream service returned invalid JSON")

    if not isinstance(posts, list):
        raise HttpError(502, "upstream service returned unexpected data")

    return [post["title"] for post in posts
            if isinstance(post, dict) and post.get("userId") == 2]
