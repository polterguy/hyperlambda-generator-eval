from collections import Counter

import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/albums", timeout=10
        )
        result.raise_for_status()
        albums = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch albums.") from exc

    if not isinstance(albums, list):
        raise HttpError(502, "The album service returned an invalid response.")

    counts = Counter()
    for album in albums:
        if not isinstance(album, dict) or type(album.get("userId")) is not int:
            raise HttpError(502, "The album service returned an invalid user ID.")
        counts[album["userId"]] += 1

    return [
        {"userId": user_id, "count": count}
        for user_id, count in sorted(counts.items())
    ]
