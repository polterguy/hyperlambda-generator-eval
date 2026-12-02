import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://crawler-test.com/links/image_links"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to download the page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    images = 0
    missing_alt = 0
    for img in soup.find_all("img"):
        if img.find_parent("a") is None:
            continue
        images += 1
        alt = img.get("alt")
        if alt is None or (isinstance(alt, str) and alt.strip() == ""):
            missing_alt += 1

    log("info", "counted image links", images=images, missingAlt=missing_alt)
    return {"images": images, "missingAlt": missing_alt}
