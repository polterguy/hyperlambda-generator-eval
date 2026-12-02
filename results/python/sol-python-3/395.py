from urllib.parse import urlsplit

import requests
from lxml import etree
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a nonempty string")

    url = url.strip()
    try:
        address = urlsplit(url)
        if address.scheme not in ("http", "https") or not address.hostname:
            raise ValueError
        _ = address.port
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS address") from None

    try:
        with requests.get(url, timeout=(5, 20)) as download:
            download.raise_for_status()
            data = download.content
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS address") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the sitemap") from None

    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        root = etree.fromstring(data, parser=parser)
    except etree.XMLSyntaxError:
        raise HttpError(422, "The sitemap is not valid XML") from None

    root_name = etree.QName(root)
    if root_name.localname != "urlset":
        return []

    prefix = f"{{{root_name.namespace}}}" if root_name.namespace else ""
    return [
        "".join(loc.itertext())
        for entry in root.iterchildren(f"{prefix}url")
        for loc in entry.iterchildren(f"{prefix}loc")
    ]
