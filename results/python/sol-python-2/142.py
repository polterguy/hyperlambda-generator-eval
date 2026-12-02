import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/comments", timeout=10
        )
        result.raise_for_status()
        comments = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch comments.") from exc

    if not isinstance(comments, list) or any(
        not isinstance(comment, dict) or type(comment.get("postId")) is not int
        for comment in comments
    ):
        raise HttpError(502, "The comments service returned an invalid response.")

    return {"count": sum(comment["postId"] == 1 for comment in comments)}
