from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url is required and must be a string.")

    url = url.strip()
    try:
        parsed = urlsplit(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError
        _ = parsed.port
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None

    try:
        with requests.get(url, timeout=10) as page:
            page.raise_for_status()
            charset = page.encoding if "charset=" in page.headers.get(
                "Content-Type", ""
            ).lower() else None
            title = BeautifulSoup(
                page.content, "html.parser", from_encoding=charset
            ).find("title")
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None
    except requests.exceptions.Timeout:
        raise HttpError(504, "The page request timed out.") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the page.") from None

    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    return title.get_text() if title is not None else ""
