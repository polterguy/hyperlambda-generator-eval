from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url is required")

    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL")

    try:
        page = requests.get(url.strip(), timeout=20)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the URL")

    soup = BeautifulSoup(page.text, "html.parser")
    for link in soup.find_all("link"):
        rel = link.get("rel", [])
        if isinstance(rel, str):
            rel = rel.split()
        if any(value.lower() == "canonical" for value in rel):
            href = link.get("href")
            return href if href is not None else "none"

    return "none"
