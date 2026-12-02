import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://crawler-test.com/links/image_links"

    try:
        page = requests.get(url, timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Unable to download the page: {exc}")

    soup = BeautifulSoup(page.text, "lxml")
    images = soup.select("a img")
    missing_alt = sum(
        1 for image in images
        if image.get("alt") is None or not image.get("alt").strip()
    )

    return {"images": len(images), "missingAlt": missing_alt}
