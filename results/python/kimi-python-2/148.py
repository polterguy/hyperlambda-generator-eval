from runtime import HttpError
import requests


def handle(args, request, response):
    try:
        resp = requests.get(
            "https://jsonplaceholder.typicode.com/photos", timeout=30
        )
        resp.raise_for_status()
        photos = resp.json()
    except Exception as exc:
        raise HttpError(502, f"Failed to fetch photos: {exc}")

    if not isinstance(photos, list):
        raise HttpError(502, "Unexpected response format")

    count = sum(1 for photo in photos
                if isinstance(photo, dict) and photo.get("albumId") == 1)

    return {"count": count}
