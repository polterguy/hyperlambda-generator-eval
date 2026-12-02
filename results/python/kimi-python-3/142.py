import requests

from runtime import HttpError, log

COMMENTS_URL = "https://jsonplaceholder.typicode.com/comments"


def handle(args, request, response):
    try:
        resp = requests.get(COMMENTS_URL, timeout=30)
        resp.raise_for_status()
        comments = resp.json()
    except requests.RequestException as exc:
        log("error", "failed to fetch comments", error=str(exc))
        raise HttpError(502, "Failed to fetch comments from upstream service")
    except ValueError as exc:
        log("error", "invalid JSON from upstream", error=str(exc))
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(comments, list):
        raise HttpError(502, "Upstream service returned unexpected data")

    count = sum(1 for comment in comments if isinstance(comment, dict) and comment.get("postId") == 1)

    return {"count": count}
