import requests

from runtime import HttpError, log

POSTS_URL = "https://jsonplaceholder.typicode.com/posts"


def handle(args, request, response):
    try:
        resp = requests.get(POSTS_URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch posts", error=str(exc))
        raise HttpError(502, "Failed to fetch posts from upstream service")

    try:
        posts = resp.json()
    except ValueError:
        log("error", "upstream response was not valid JSON")
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(posts, list):
        log("error", "upstream response was not a JSON array")
        raise HttpError(502, "Upstream service returned unexpected data")

    count = sum(1 for post in posts if isinstance(post, dict) and post.get("userId") == 1)

    return {"count": count}
