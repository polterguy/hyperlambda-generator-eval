from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

import requests
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A non-empty string argument 'url' is required.")

    url = url.strip()
    parsed_url = urlsplit(url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise HttpError(400, "Argument 'url' must be an HTTP or HTTPS URL.")

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the sitemap index.")

    try:
        root = ET.fromstring(result.content)
    except ET.ParseError:
        raise HttpError(502, "The downloaded document is not valid XML.")

    def local_name(element):
        return element.tag.rsplit("}", 1)[-1]

    sitemap_index = root if local_name(root) == "sitemapindex" else next(
        (element for element in root.iter() if local_name(element) == "sitemapindex"),
        None,
    )
    if sitemap_index is None:
        raise HttpError(502, "The XML document does not contain a sitemap index.")

    addresses = []
    for sitemap in sitemap_index:
        if local_name(sitemap) != "sitemap":
            continue
        for child in sitemap:
            if local_name(child) == "loc" and child.text:
                addresses.append(child.text.strip())
                break

    return addresses
