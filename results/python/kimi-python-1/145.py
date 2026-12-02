import requests

from runtime import HttpError, log

ALBUMS_URL = "https://jsonplaceholder.typicode.com/albums"


def handle(args, request, response):
    try:
        resp = requests.get(ALBUMS_URL, timeout=30)
        resp.raise_for_status()
        albums = resp.json()
    except requests.RequestException as exc:
        log("error", "failed to fetch albums", error=str(exc))
        raise HttpError(502, f"Could not fetch albums: {exc}")
    except ValueError:
        log("error", "albums response was not valid JSON")
        raise HttpError(502, "Albums service returned invalid JSON")

    if not isinstance(albums, list):
        raise HttpError(502, "Albums service returned unexpected data")

    counts = {}
    for album in albums:
        if not isinstance(album, dict) or "userId" not in album:
            continue
        user_id = album["userId"]
        counts[user_id] = counts.get(user_id, 0) + 1

    return [
        {"userId": user_id, "count": count}
        for user_id, count in sorted(counts.items())
    ]
