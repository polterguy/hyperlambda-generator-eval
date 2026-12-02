import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/photos",
            timeout=20,
        )
        result.raise_for_status()
        photos = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Failed to fetch photos") from exc
    except ValueError as exc:
        raise HttpError(502, "Invalid JSON response") from exc

    if not isinstance(photos, list):
        raise HttpError(502, "Invalid photos response")

    return {"count": sum(
        1 for photo in photos
        if isinstance(photo, dict) and photo.get("albumId") == 1
    )}
