import requests

from runtime import HttpError, log

COMMENTS_URL = "https://jsonplaceholder.typicode.com/comments"


def handle(args, request, response):
    try:
        http_response = requests.get(COMMENTS_URL, timeout=30)
        http_response.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch comments", url=COMMENTS_URL, error=str(exc))
        raise HttpError(502, f"failed to fetch comments: {exc}")

    try:
        comments = http_response.json()
    except ValueError:
        raise HttpError(502, "upstream response was not valid JSON")

    if not isinstance(comments, list):
        raise HttpError(502, "upstream response was not a JSON array")

    count = sum(1 for comment in comments if isinstance(comment, dict) and comment.get("postId") == 1)

    log("info", "counted comments", post_id=1, count=count)
    return {"count": count}
