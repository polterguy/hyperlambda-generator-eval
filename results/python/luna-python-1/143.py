import requests


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/posts", timeout=15
        )
        result.raise_for_status()
        posts = result.json()
        if not isinstance(posts, list):
            raise ValueError("Expected a JSON array of posts")
        lengths = [len(post["title"]) for post in posts]
        if not lengths:
            raise ValueError("No posts returned")
        return {"avg_title_length": sum(lengths) // len(lengths)}
    except Exception:
        from runtime import HttpError
        raise HttpError(502, "Unable to fetch posts")
