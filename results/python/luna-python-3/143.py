import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get("https://jsonplaceholder.typicode.com/posts", timeout=15)
        result.raise_for_status()
        posts = result.json()
        if not isinstance(posts, list) or not posts:
            raise ValueError("Expected a non-empty array of posts")
        avg = sum(len(post["title"]) for post in posts) // len(posts)
    except Exception as exc:
        raise HttpError(502, f"Could not fetch posts: {exc}") from exc

    return {"avg_title_length": avg}
