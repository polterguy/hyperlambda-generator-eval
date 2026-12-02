from urllib.parse import urlsplit

import requests
from lxml import etree

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url or any(
        char.isspace() or ord(char) < 32 or ord(char) == 127 for char in url
    ):
        raise HttpError(400, "url must be a non-empty HTTP or HTTPS URL.")

    try:
        parts = urlsplit(url)
        port = parts.port
        if (
            parts.scheme not in ("http", "https")
            or not parts.hostname
            or port == 0
        ):
            raise ValueError
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None

    try:
        with requests.get(url, timeout=(5, 20)) as download:
            download.raise_for_status()
            xml = download.content
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None
    except requests.exceptions.Timeout:
        raise HttpError(504, "The sitemap index download timed out.") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the sitemap index.") from None

    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        root = etree.fromstring(xml, parser=parser)
    except etree.XMLSyntaxError:
        raise HttpError(422, "The downloaded sitemap index is not valid XML.") from None

    name = etree.QName(root)
    if name.localname != "sitemapindex":
        raise HttpError(422, "The XML root element must be sitemapindex.")

    prefix = f"{{{name.namespace}}}" if name.namespace else ""
    addresses = []
    for sitemap in root.iterchildren(tag=f"{prefix}sitemap"):
        loc = sitemap.find(f"{prefix}loc")
        if loc is not None and loc.text and loc.text.strip():
            addresses.append(loc.text.strip())
    return addresses
