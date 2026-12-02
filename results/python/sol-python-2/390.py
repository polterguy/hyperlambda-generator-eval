from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a non-empty string.")

    url = url.strip()
    try:
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError
        _ = parsed.port
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None

    try:
        with requests.get(url, timeout=(5, 15)) as page:
            page.raise_for_status()
            soup = BeautifulSoup(page.content, "html.parser")
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None
    except requests.exceptions.Timeout:
        raise HttpError(504, "The page took too long to respond.") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the page.") from None

    meta = soup.find("meta", attrs={"name": "description"})
    return meta.get("content") if meta is not None else None
