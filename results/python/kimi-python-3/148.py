import requests
from runtime import HttpError, log


def handle(args, request, response):
    url = "https://jsonplaceholder.typicode.com/photos"
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        photos = resp.json()
    except requests.RequestException as exc:
        log("error", "Failed to fetch photos", error=str(exc))
        raise HttpError(502, "Failed to fetch photos from upstream service")
    except ValueError:
        log("error", "Upstream response was not valid JSON")
        raise HttpError(502, "Upstream service returned invalid JSON")

    if not isinstance(photos, list):
        raise HttpError(502, "Unexpected response format from upstream service")

    count = sum(1 for photo in photos if isinstance(photo, dict) and photo.get("albumId") == 1)
    return {"count": count}
