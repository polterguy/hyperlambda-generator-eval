from urllib.parse import urlsplit
from xml.etree import ElementTree

import requests

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url is required and must be a non-empty string.")

    url = url.strip()
    try:
        address = urlsplit(url)
        hostname = address.hostname
        port = address.port
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.") from None

    if address.scheme not in {"http", "https"} or not hostname or port == 0:
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.")

    try:
        with requests.get(url, timeout=(5, 30)) as sitemap:
            sitemap.raise_for_status()
            root = ElementTree.fromstring(sitemap.content)
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the sitemap.") from None
    except (ElementTree.ParseError, LookupError, ValueError):
        raise HttpError(502, "The sitemap is not valid XML.") from None

    namespace = root.tag.rpartition("}")[0] + "}" if root.tag.startswith("{") else ""
    if root.tag != f"{namespace}urlset":
        raise HttpError(502, "The sitemap must have a urlset root element.")

    return [
        "".join(loc.itertext())
        for entry in root.findall(f"{namespace}url")
        for loc in entry.findall(f"{namespace}loc")
    ]
