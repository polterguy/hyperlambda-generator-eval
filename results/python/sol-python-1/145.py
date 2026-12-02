from collections import Counter

import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/albums", timeout=10
        )
        upstream.raise_for_status()
        albums = upstream.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch albums.") from exc

    if not isinstance(albums, list):
        raise HttpError(502, "The album service did not return an array.")

    counts = Counter()
    for album in albums:
        if not isinstance(album, dict) or type(album.get("userId")) is not int:
            raise HttpError(502, "The album service returned an invalid user ID.")
        counts[album["userId"]] += 1

    return [
        {"userId": user_id, "count": counts[user_id]}
        for user_id in sorted(counts)
    ]
