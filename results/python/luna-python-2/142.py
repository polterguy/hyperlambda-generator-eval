import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/comments",
            timeout=20,
        )
        result.raise_for_status()
        comments = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Failed to fetch comments") from exc

    if not isinstance(comments, list):
        raise HttpError(502, "Invalid comments response")

    return {"count": sum(
        1 for comment in comments
        if isinstance(comment, dict) and comment.get("postId") == 1
    )}
