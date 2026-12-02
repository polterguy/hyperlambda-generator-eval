import xml.etree.ElementTree as ET

import requests

from runtime import HttpError, log

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
INTERNAL_PREFIX = "https://crawler-test.com"


def handle(args, request, response):
    try:
        resp = requests.get(SITEMAP_URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to download sitemap", url=SITEMAP_URL, error=str(exc))
        raise HttpError(502, f"Failed to download sitemap: {exc}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        log("error", "Failed to parse sitemap XML", error=str(exc))
        raise HttpError(502, f"Failed to parse sitemap XML: {exc}")

    internal = 0
    external = 0
    for element in root.iter():
        # Match "loc" regardless of XML namespace.
        if element.tag.rsplit("}", 1)[-1] == "loc" and element.text:
            url = element.text.strip()
            if url.startswith(INTERNAL_PREFIX):
                internal += 1
            else:
                external += 1

    log("info", "Sitemap parsed", url=SITEMAP_URL, internal=internal, external=external)
    return {"internal": internal, "external": external}
