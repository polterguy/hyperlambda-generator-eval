from runtime import HttpError, path, virtual, db_path, log

import xml.etree.ElementTree as ET

import requests

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"


def handle(args, request, response):
    p = args.get("path")
    if p is None or not isinstance(p, str):
        raise HttpError(400, 'Missing or invalid mandatory argument "path": it must be a string.')

    http_response = requests.get(SITEMAP_URL, timeout=30)
    http_response.raise_for_status()

    root = ET.fromstring(http_response.content)

    addresses = []
    for element in root.iter():
        tag = element.tag
        if isinstance(tag, str) and tag.rsplit("}", 1)[-1] == "loc":
            address = element.text or ""
            if p in address:
                addresses.append(address)

    return addresses
