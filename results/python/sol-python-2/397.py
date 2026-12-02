from urllib.parse import urlsplit
from xml.etree import ElementTree

import requests

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a non-empty string")

    url = url.strip()
    try:
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            raise ValueError
    except ValueError as exc:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL") from exc

    try:
        with requests.get(url, timeout=(5, 30)) as sitemap:
            sitemap.raise_for_status()
            document = sitemap.content
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema) as exc:
        raise HttpError(400, "Invalid sitemap URL") from exc
    except requests.exceptions.Timeout as exc:
        raise HttpError(504, "The sitemap download timed out") from exc
    except requests.exceptions.RequestException as exc:
        raise HttpError(502, "Could not download the sitemap") from exc

    try:
        root = ElementTree.fromstring(document)
    except (ElementTree.ParseError, LookupError, ValueError) as exc:
        raise HttpError(502, "The downloaded sitemap is not valid XML") from exc

    return [
        "".join(element.itertext())
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1] == "loc"
    ]
