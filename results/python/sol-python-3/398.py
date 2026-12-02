import xml.etree.ElementTree as ET

import requests
from runtime import HttpError

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"


def handle(args, request, response):
    needle = args.get("path")
    if not isinstance(needle, str):
        raise HttpError(400, "The 'path' argument is required and must be a string.")

    try:
        with requests.get(SITEMAP_URL, timeout=15) as sitemap:
            sitemap.raise_for_status()
            root = ET.fromstring(sitemap.content)
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download the sitemap.") from exc
    except ET.ParseError as exc:
        raise HttpError(502, "The sitemap contains invalid XML.") from exc

    addresses = []
    for element in root.iter("{*}loc"):
        address = (element.text or "").strip()
        if address and needle in address:
            addresses.append(address)
    return addresses
