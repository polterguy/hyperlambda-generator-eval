import requests


def handle(args, request, response):
    result = requests.get(
        "https://jsonplaceholder.typicode.com/comments",
        timeout=30,
    )
    result.raise_for_status()
    comments = result.json()
    return {"count": sum(1 for comment in comments if comment.get("postId") == 1)}
