import requests

from runtime import HttpError, log

ALBUMS_URL = "https://jsonplaceholder.typicode.com/albums"


def handle(args, request, response):
    try:
        r = requests.get(ALBUMS_URL, timeout=30)
        r.raise_for_status()
        albums = r.json()
    except requests.RequestException as e:
        log("error", "Failed to fetch albums", error=str(e))
        raise HttpError(502, f"Failed to fetch albums: {e}")
    except ValueError:
        log("error", "Upstream returned invalid JSON")
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(albums, list):
        raise HttpError(502, "Unexpected response format from upstream service")

    counts = {}
    for album in albums:
        if isinstance(album, dict) and "userId" in album:
            uid = album["userId"]
            counts[uid] = counts.get(uid, 0) + 1

    result = [
        {"userId": uid, "count": count}
        for uid, count in sorted(counts.items(), key=lambda item: item[0])
    ]

    log("info", "Counted albums per user", users=len(result), albums=sum(counts.values()))
    return result
