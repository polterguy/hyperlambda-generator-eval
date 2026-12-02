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
        parsed = urlsplit(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError
        _ = parsed.port
    except ValueError as exc:
        raise HttpError(400, "url must be a valid HTTP or HTTPS address") from exc

    try:
        with requests.get(url, timeout=(5, 20)) as sitemap:
            sitemap.raise_for_status()
            content = sitemap.content
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema) as exc:
        raise HttpError(400, "url must be a valid HTTP or HTTPS address") from exc
    except requests.exceptions.RequestException as exc:
        raise HttpError(502, "Could not download the sitemap") from exc

    try:
        root = ElementTree.fromstring(content)
    except (ElementTree.ParseError, LookupError, ValueError) as exc:
        raise HttpError(502, "The sitemap is not valid XML") from exc

    return [
        "".join(element.itertext())
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1] == "loc"
    ]
