import requests

from runtime import HttpError, log


def handle(args, request, response):
    try:
        resp = requests.get(
            "https://jsonplaceholder.typicode.com/posts", timeout=30
        )
        resp.raise_for_status()
        posts = resp.json()
    except requests.RequestException as exc:
        log("error", "failed to fetch posts", error=str(exc))
        raise HttpError(502, f"Failed to fetch posts: {exc}")
    except ValueError as exc:
        log("error", "invalid JSON in posts response", error=str(exc))
        raise HttpError(502, "Posts endpoint returned invalid JSON")

    if not isinstance(posts, list) or not posts:
        raise HttpError(502, "Posts endpoint did not return a non-empty array")

    total = 0
    count = 0
    for post in posts:
        title = post.get("title")
        if title is None:
            continue
        total += len(str(title))
        count += 1

    if count == 0:
        raise HttpError(502, "No posts with a title field were found")

    avg_title_length = total // count
    log("info", "computed average title length", avg_title_length=avg_title_length, posts=count)

    return {"avg_title_length": avg_title_length}
