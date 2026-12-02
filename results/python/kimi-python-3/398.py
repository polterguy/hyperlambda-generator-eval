from xml.etree import ElementTree

import requests

from runtime import HttpError, path, virtual, db_path, log

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"


def handle(args, request, response):
    needle = args.get("path")
    if needle is None or not isinstance(needle, str):
        raise HttpError(400, 'Missing or invalid mandatory argument "path": it must be a string.')

    try:
        http_response = requests.get(SITEMAP_URL, timeout=30)
        http_response.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to download sitemap", url=SITEMAP_URL, error=str(exc))
        raise HttpError(502, "Failed to download the sitemap.")

    try:
        root = ElementTree.fromstring(http_response.content)
    except ElementTree.ParseError as exc:
        log("error", "Failed to parse sitemap XML", url=SITEMAP_URL, error=str(exc))
        raise HttpError(502, "Failed to parse the sitemap XML.")

    addresses = []
    for element in root.iter():
        # Match the local tag name regardless of any XML namespace.
        if element.tag.rsplit("}", 1)[-1] == "loc" and element.text:
            address = element.text.strip()
            if needle in address:
                addresses.append(address)

    return addresses
