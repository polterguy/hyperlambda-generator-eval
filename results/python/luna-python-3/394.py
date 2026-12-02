import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = "https://crawler-test.com/links/image_links"

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Unable to download page: {exc}")

    soup = BeautifulSoup(result.text, "lxml")
    images = soup.select("a img")
    missing_alt = sum(
        1 for image in images
        if not image.has_attr("alt") or not image.get("alt", "").strip()
    )

    return {"images": len(images), "missingAlt": missing_alt}
