import requests

from runtime import HttpError, path, virtual, db_path, log

URL = "https://jsonplaceholder.typicode.com/posts"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch posts", error=str(exc))
        raise HttpError(502, "Failed to fetch posts from upstream service")

    try:
        posts = resp.json()
    except ValueError:
        raise HttpError(502, "Upstream service did not return valid JSON")

    if not isinstance(posts, list) or not posts:
        raise HttpError(502, "Upstream service did not return a non-empty array of posts")

    titles = []
    for post in posts:
        if not isinstance(post, dict) or not isinstance(post.get("title"), str):
            raise HttpError(502, "A post without a valid title was encountered")
        titles.append(post["title"])

    total_length = sum(len(title) for title in titles)
    avg_title_length = total_length // len(titles)

    return {"avg_title_length": avg_title_length}
