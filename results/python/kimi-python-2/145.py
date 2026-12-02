import requests

from runtime import HttpError, path, virtual, db_path, log

ALBUMS_URL = "https://jsonplaceholder.typicode.com/albums"


def handle(args, request, response):
    try:
        res = requests.get(ALBUMS_URL, timeout=30)
        res.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch albums: {exc}")

    albums = res.json()
    if not isinstance(albums, list):
        raise HttpError(502, "Unexpected response format: expected a JSON array")

    counts = {}
    for album in albums:
        user_id = album["userId"]
        counts[user_id] = counts.get(user_id, 0) + 1

    return [{"userId": user_id, "count": counts[user_id]} for user_id in sorted(counts)]
