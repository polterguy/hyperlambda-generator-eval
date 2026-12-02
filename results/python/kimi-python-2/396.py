import xml.etree.ElementTree as ET

import requests

from runtime import HttpError, path, virtual, db_path, log

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
INTERNAL_PREFIX = "https://crawler-test.com"


def _local_name(tag):
    """Return the tag name without any XML namespace."""
    if isinstance(tag, str):
        return tag.rsplit("}", 1)[-1]
    return ""


def handle(args, request, response):
    try:
        resp = requests.get(
            SITEMAP_URL,
            timeout=30,
            headers={"User-Agent": "sitemap-counter/1.0", "Accept": "application/xml, text/xml, */*"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download sitemap: {exc}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(502, f"Failed to parse sitemap XML: {exc}")

    internal = 0
    external = 0

    for elem in root.iter():
        if _local_name(elem.tag) != "loc":
            continue
        url = (elem.text or "").strip()
        if not url:
            continue
        if url.startswith(INTERNAL_PREFIX):
            internal += 1
        else:
            external += 1

    log("info", "sitemap counted", internal=internal, external=external)

    return {"internal": internal, "external": external}
