import requests

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        resp = requests.get("https://jsonplaceholder.typicode.com/posts", timeout=30)
        resp.raise_for_status()
        posts = resp.json()
    except requests.RequestException as exc:
        log("error", "failed to fetch posts", error=str(exc))
        raise HttpError(502, "Failed to fetch posts from upstream service")
    except ValueError:
        log("error", "invalid JSON received from upstream")
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(posts, list):
        raise HttpError(502, "Upstream service returned unexpected data")

    count = sum(1 for post in posts if isinstance(post, dict) and post.get("userId") == 1)
    return {"count": count}
