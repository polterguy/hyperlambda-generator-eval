import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://crawler-test.com/links/image_links"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to download page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to download {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    images = soup.select("a img")
    total = len(images)

    missing_alt = 0
    for img in images:
        alt = img.get("alt")
        if alt is None or alt.strip() == "":
            missing_alt += 1

    log("info", "parsed image links", url=URL, images=total, missingAlt=missing_alt)

    return {
        "images": total,
        "missingAlt": missing_alt,
    }
