from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url string is required.")

    url = url.strip()
    try:
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError
    except ValueError:
        raise HttpError(400, "The url must be an absolute HTTP or HTTPS URL.")

    try:
        page = requests.get(url, timeout=15)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Could not download the page.")

    soup = BeautifulSoup(page.text, "html.parser")
    meta = soup.find("meta", attrs={"name": "description"})
    return meta.get("content") if meta else None
