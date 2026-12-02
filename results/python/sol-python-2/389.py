from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url is required and must be a nonempty string.")

    url = url.strip()
    try:
        parsed = urlsplit(url)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.port == 0
        ):
            raise ValueError
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None

    try:
        with requests.get(url, timeout=(5, 15), stream=True) as page:
            page.raise_for_status()
            html = bytearray()
            for chunk in page.iter_content(chunk_size=65536):
                html.extend(chunk)
                if len(html) > 5 * 1024 * 1024:
                    raise HttpError(502, "The remote page is too large.")
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None
    except requests.exceptions.Timeout:
        raise HttpError(504, "The remote page did not respond in time.") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the remote page.") from None

    title = BeautifulSoup(bytes(html), "html.parser").find("title")
    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    return title.get_text(strip=True) if title is not None else ""
