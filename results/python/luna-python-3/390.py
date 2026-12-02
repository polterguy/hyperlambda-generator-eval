from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid URL is required.")

    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "A valid HTTP or HTTPS URL is required.")

    try:
        page = requests.get(url, timeout=15)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the requested page.")

    soup = BeautifulSoup(page.text, "html.parser")
    meta = soup.find("meta", attrs={"name": "description"})
    return meta.get("content") if meta else None
