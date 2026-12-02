from urllib.parse import urlsplit

import requests
from lxml import etree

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
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.") from None

    try:
        with requests.get(url, timeout=(5, 15), stream=True) as download:
            download.raise_for_status()
            data = bytearray()
            for chunk in download.iter_content(chunk_size=65536):
                data.extend(chunk)
                if len(data) > 50 * 1024 * 1024:
                    raise HttpError(422, "The sitemap exceeds 50 MiB.")
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.") from None
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap.") from None

    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        root = etree.fromstring(bytes(data), parser=parser)
    except etree.XMLSyntaxError:
        raise HttpError(422, "The downloaded sitemap is not valid XML.") from None

    namespace = etree.QName(root).namespace
    prefix = f"{{{namespace}}}" if namespace else ""
    pages = secure = 0
    for entry in root.iterchildren(tag=prefix + "url"):
        pages += 1
        for loc in entry.iterchildren(tag=prefix + "loc"):
            if (loc.text or "").strip().startswith("https://"):
                secure += 1

    return {"pages": pages, "secure": secure}
