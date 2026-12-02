import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/posts", timeout=10
        )
        upstream.raise_for_status()
        posts = upstream.json()
    except requests.exceptions.Timeout as exc:
        raise HttpError(504, "The posts service timed out.") from exc
    except requests.exceptions.RequestException as exc:
        raise HttpError(502, "Could not fetch posts from the upstream service.") from exc

    if not isinstance(posts, list) or any(
        not isinstance(post, dict) or "userId" not in post for post in posts
    ):
        raise HttpError(502, "The posts service returned an unexpected response.")

    return {"count": sum(post["userId"] == 1 for post in posts)}
