import requests

from runtime import HttpError

POSTS_URL = "https://jsonplaceholder.typicode.com/posts"


def handle(args, request, response):
    try:
        resp = requests.get(POSTS_URL, timeout=30)
        resp.raise_for_status()
        posts = resp.json()
    except requests.RequestException as exc:
        raise HttpError(502, f"failed to fetch posts: {exc}")
    except ValueError:
        raise HttpError(502, "response was not valid JSON")

    if not isinstance(posts, list):
        raise HttpError(502, "expected a JSON array of posts")

    lengths = [len(post["title"]) for post in posts]
    avg = int(sum(lengths) / len(lengths)) if lengths else 0
    return {"avg_title_length": avg}
