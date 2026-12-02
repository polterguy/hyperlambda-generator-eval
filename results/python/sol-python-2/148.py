import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/photos", timeout=10
        )
        upstream.raise_for_status()
        photos = upstream.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch photos.") from exc

    if not isinstance(photos, list) or any(
        not isinstance(photo, dict) or type(photo.get("albumId")) is not int
        for photo in photos
    ):
        raise HttpError(502, "Unexpected photo data.")

    return {"count": sum(photo["albumId"] == 1 for photo in photos)}
