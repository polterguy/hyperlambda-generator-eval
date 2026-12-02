from collections import Counter

import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/albums",
            timeout=20,
        )
        result.raise_for_status()
        albums = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Failed to fetch albums") from exc

    if not isinstance(albums, list):
        raise HttpError(502, "The albums response is not an array")

    counts = Counter()
    for album in albums:
        if not isinstance(album, dict) or "userId" not in album:
            raise HttpError(502, "The albums response contains an invalid album")
        counts[album["userId"]] += 1

    return [{"userId": user_id, "count": count} for user_id, count in counts.items()]
