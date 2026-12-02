from urllib.parse import urlsplit

import requests
from lxml import etree

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a nonempty string.")

    url = url.strip()
    try:
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            raise ValueError
        _ = parts.port
    except ValueError as exc:
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.") from exc

    try:
        with requests.get(url, timeout=(5, 20)) as upstream:
            upstream.raise_for_status()
            document = upstream.content
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema) as exc:
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.") from exc
    except requests.exceptions.RequestException as exc:
        raise HttpError(502, "Could not download the sitemap index.") from exc

    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        root = etree.fromstring(document, parser)
    except etree.XMLSyntaxError as exc:
        raise HttpError(422, "The downloaded sitemap index is not valid XML.") from exc

    root_name = etree.QName(root)
    if root_name.localname != "sitemapindex":
        raise HttpError(422, "The downloaded XML is not a sitemap index.")

    prefix = f"{{{root_name.namespace}}}" if root_name.namespace else ""
    addresses = []
    for sitemap in root.iterchildren(tag=f"{prefix}sitemap"):
        location = sitemap.find(f"{prefix}loc")
        if location is not None and location.text:
            address = location.text.strip()
            if address:
                addresses.append(address)
    return addresses
