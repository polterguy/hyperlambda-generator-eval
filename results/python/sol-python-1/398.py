import xml.etree.ElementTree as ET

import requests

from runtime import HttpError


SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"


def handle(args, request, response):
    substring = args.get("path")
    if not isinstance(substring, str):
        raise HttpError(400, "The 'path' argument is required and must be a string.")

    try:
        sitemap = requests.get(SITEMAP_URL, timeout=15)
        sitemap.raise_for_status()
        root = ET.fromstring(sitemap.content)
    except (requests.RequestException, ET.ParseError) as exc:
        raise HttpError(502, "Could not download or parse the sitemap.") from exc

    addresses = []
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] == "loc" and element.text is not None:
            address = element.text.strip()
            if address and substring in address:
                addresses.append(address)
    return addresses
