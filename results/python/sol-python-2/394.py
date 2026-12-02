import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get(
            "https://crawler-test.com/links/image_links", timeout=15
        )
        page.raise_for_status()
    except requests.exceptions.Timeout as exc:
        raise HttpError(504, "Timed out downloading the HTML page.") from exc
    except requests.exceptions.RequestException as exc:
        raise HttpError(502, "Could not download the HTML page.") from exc

    document = BeautifulSoup(page.content, "lxml")
    images = document.select("a img")
    return {
        "images": len(images),
        "missingAlt": sum(image.get("alt", "") == "" for image in images),
    }
