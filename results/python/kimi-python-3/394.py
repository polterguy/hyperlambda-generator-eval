import requests
from bs4 import BeautifulSoup

from runtime import HttpError

URL = "https://crawler-test.com/links/image_links"


def handle(args, request, response):
    try:
        page = requests.get(
            URL,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; image-link-counter)"},
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download {URL}: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")

    images = 0
    missing_alt = 0
    for link in soup.find_all("a"):
        for img in link.find_all("img"):
            images += 1
            alt = img.get("alt")
            if alt is None or alt.strip() == "":
                missing_alt += 1

    return {"images": images, "missingAlt": missing_alt}
