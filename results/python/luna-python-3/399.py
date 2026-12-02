from xml.etree import ElementTree

import requests
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url is required")

    url = url.strip()
    if not url.startswith(("http://", "https://")):
        raise HttpError(400, "url must be an HTTP or HTTPS address")

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the sitemap index")

    try:
        root = ElementTree.fromstring(result.content)
    except ElementTree.ParseError:
        raise HttpError(502, "The sitemap index contains invalid XML")

    def local_name(tag):
        return tag.rsplit("}", 1)[-1]

    if local_name(root.tag) != "sitemapindex":
        raise HttpError(502, "The document is not a sitemap index")

    addresses = []
    for sitemap in root:
        if local_name(sitemap.tag) != "sitemap":
            continue
        for element in sitemap:
            if local_name(element.tag) == "loc" and element.text:
                addresses.append(element.text.strip())
                break

    return addresses
