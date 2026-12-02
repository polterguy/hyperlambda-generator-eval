import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        resp = requests.get("https://jsonplaceholder.typicode.com/photos", timeout=30)
    except requests.RequestException as exc:
        log("error", "failed to fetch photos", error=str(exc))
        raise HttpError(502, "failed to fetch photos")

    if resp.status_code != 200:
        log("error", "unexpected status from photos endpoint", status=resp.status_code)
        raise HttpError(502, "failed to fetch photos")

    try:
        photos = resp.json()
    except ValueError:
        raise HttpError(502, "invalid response from photos endpoint")

    if not isinstance(photos, list):
        raise HttpError(502, "invalid response from photos endpoint")

    count = sum(1 for photo in photos if isinstance(photo, dict) and photo.get("albumId") == 1)

    return {"count": count}
