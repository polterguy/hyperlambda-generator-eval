import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        r = requests.get("https://jsonplaceholder.typicode.com/posts", timeout=30)
        r.raise_for_status()
    except requests.RequestException as e:
        raise HttpError(502, f"failed to fetch posts: {e}")
    posts = r.json()
    count = sum(1 for post in posts if post.get("userId") == 1)
    return {"count": count}
