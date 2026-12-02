from urllib.parse import urlsplit
from xml.etree import ElementTree

import requests

from runtime import HttpError


SITEMAP_NAMESPACE = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
MAX_SITEMAP_BYTES = 50 * 1024 * 1024


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a non-empty string.")

    url = url.strip()
    try:
        address = urlsplit(url)
        if address.scheme not in ("http", "https") or not address.hostname:
            raise ValueError("Invalid sitemap URL")
        _ = address.port
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.") from None

    try:
        with requests.get(url, timeout=(5, 15), stream=True) as download:
            download.raise_for_status()
            content = bytearray()
            for chunk in download.iter_content(chunk_size=64 * 1024):
                if len(content) + len(chunk) > MAX_SITEMAP_BYTES:
                    raise HttpError(502, "The sitemap exceeds 50 MiB.")
                content.extend(chunk)
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the sitemap.") from None

    try:
        root = ElementTree.fromstring(content)
    except (ElementTree.ParseError, LookupError, ValueError):
        raise HttpError(502, "The sitemap is not valid XML.") from None

    if root.tag == SITEMAP_NAMESPACE + "urlset":
        namespace = SITEMAP_NAMESPACE
    elif root.tag == "urlset":
        namespace = ""
    else:
        return {"pages": 0, "secure": 0}

    pages = secure = 0
    for page in root.iterfind(namespace + "url"):
        pages += 1
        location = page.findtext(namespace + "loc", default="")
        if location.strip().startswith("https://"):
            secure += 1

    return {"pages": pages, "secure": secure}
