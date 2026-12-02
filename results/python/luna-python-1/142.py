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
        raise HttpError(502, "Unable to fetch comments") from exc

    if not isinstance(comments, list):
        raise HttpError(502, "Unexpected response from comments service")

    return {"count": sum(
        1 for comment in comments
        if isinstance(comment, dict) and comment.get("postId") == 1
    )}
