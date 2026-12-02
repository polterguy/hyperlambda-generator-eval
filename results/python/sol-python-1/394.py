import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get(
            "https://crawler-test.com/links/image_links", timeout=15
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download the HTML page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    images = soup.select("a img")
    return {
        "images": len(images),
        "missingAlt": sum(image.get("alt", "") == "" for image in images),
    }
