import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = "https://crawler-test.com/links/image_links"
    try:
        page = requests.get(url, timeout=20)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the page")

    soup = BeautifulSoup(page.text, "html.parser")
    linked_images = [
        image for image in soup.find_all("img")
        if image.find_parent("a") is not None
    ]
    missing_alt = sum(
        1 for image in linked_images
        if not str(image.get("alt", "")).strip()
    )

    return {"images": len(linked_images), "missingAlt": missing_alt}
