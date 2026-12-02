import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/photos",
            timeout=30,
        )
        result.raise_for_status()
        photos = result.json()
    except (requests.RequestException, ValueError):
        raise HttpError(502, "Could not fetch photos")

    if not isinstance(photos, list):
        raise HttpError(502, "Invalid photos response")

    return {"count": sum(
        1 for photo in photos
        if isinstance(photo, dict) and photo.get("albumId") == 1
    )}
