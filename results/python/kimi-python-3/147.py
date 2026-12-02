import requests
from runtime import HttpError, log

URL = "https://jsonplaceholder.typicode.com/posts"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=15)
        resp.raise_for_status()
        posts = resp.json()
    except requests.RequestException as e:
        log("error", "Failed to fetch posts", error=str(e))
        raise HttpError(502, "Failed to fetch posts from upstream service")
    except ValueError as e:
        log("error", "Upstream returned invalid JSON", error=str(e))
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(posts, list):
        raise HttpError(502, "Upstream service returned unexpected data")

    return [post["title"] for post in posts
            if isinstance(post, dict) and post.get("userId") == 2]
