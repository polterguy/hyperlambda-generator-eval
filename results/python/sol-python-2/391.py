from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a non-empty string")
    url = url.strip()

    try:
        parts = urlsplit(url)
        valid = parts.scheme in {"http", "https"} and bool(parts.hostname)
        parts.port  # Validate the port if one was supplied.
    except ValueError:
        valid = False
    if not valid:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL")

    try:
        with requests.get(url, timeout=(5, 15)) as page:
            page.raise_for_status()
            html = page.content
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the page") from None

    document = BeautifulSoup(html, "html.parser")
    for link in document.find_all("link", href=True):
        if any(token.lower() == "canonical" for token in link.get("rel", [])):
            return link["href"]
    return "none"
