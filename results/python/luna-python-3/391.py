from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url is required")

    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "A valid http or https url is required")

    try:
        page = requests.get(url, timeout=15)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Could not download the page")

    soup = BeautifulSoup(page.text, "html.parser")
    for link in soup.find_all("link"):
        rel = link.get("rel", [])
        if isinstance(rel, str):
            rel = rel.split()
        if any(token.lower() == "canonical" for token in rel):
            return link.get("href") or "none"

    return "none"
