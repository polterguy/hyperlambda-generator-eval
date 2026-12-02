import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/albums",
            timeout=20,
        )
        result.raise_for_status()
        albums = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Failed to fetch albums") from exc
    except ValueError as exc:
        raise HttpError(502, "Invalid albums response") from exc

    if not isinstance(albums, list):
        raise HttpError(502, "Invalid albums response")

    counts = {}
    for album in albums:
        if not isinstance(album, dict) or "userId" not in album:
            raise HttpError(502, "Invalid album data")
        user_id = album["userId"]
        counts[user_id] = counts.get(user_id, 0) + 1

    return [{"userId": user_id, "count": count} for user_id, count in counts.items()]
