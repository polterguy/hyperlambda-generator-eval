from urllib.parse import urlsplit
from xml.etree import ElementTree

import requests

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a non-empty string.")

    url = url.strip()
    try:
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            raise ValueError
        _ = parts.port
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None

    try:
        with requests.get(url, timeout=(5, 20)) as sitemap:
            sitemap.raise_for_status()
            root = ElementTree.fromstring(sitemap.content)
    except requests.exceptions.InvalidURL:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None
    except requests.exceptions.Timeout:
        raise HttpError(504, "The sitemap download timed out.") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the sitemap.") from None
    except (ElementTree.ParseError, LookupError):
        raise HttpError(502, "The downloaded sitemap is not valid XML.") from None

    return [
        "".join(element.itertext())
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1] == "loc"
    ]
