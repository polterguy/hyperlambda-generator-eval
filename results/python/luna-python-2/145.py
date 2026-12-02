import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/albums",
            timeout=15,
        )
        result.raise_for_status()
        albums = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, f"Failed to fetch albums: {exc}")

    if not isinstance(albums, list):
        raise HttpError(502, "The albums response was not an array")

    counts = {}
    for album in albums:
        if not isinstance(album, dict) or "userId" not in album:
            raise HttpError(502, "The albums response contained an invalid entry")
        user_id = album["userId"]
        counts[user_id] = counts.get(user_id, 0) + 1

    return [{"userId": user_id, "count": count} for user_id, count in counts.items()]
