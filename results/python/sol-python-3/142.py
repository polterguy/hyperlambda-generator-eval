import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/comments", timeout=10
        )
        upstream.raise_for_status()
        comments = upstream.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch comments.") from exc

    if not isinstance(comments, list) or not all(
        isinstance(comment, dict) and "postId" in comment
        for comment in comments
    ):
        raise HttpError(502, "The comments service returned an unexpected response.")

    return {"count": sum(comment["postId"] == 1 for comment in comments)}
