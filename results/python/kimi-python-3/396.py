from runtime import HttpError, path, virtual, db_path, log
import requests
import xml.etree.ElementTree as ET

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
INTERNAL_PREFIX = "https://crawler-test.com"


def handle(args, request, response):
    try:
        resp = requests.get(SITEMAP_URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise HttpError(502, f"Failed to download sitemap: {e}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as e:
        raise HttpError(502, f"Failed to parse sitemap XML: {e}")

    internal = 0
    external = 0
    for elem in root.iter():
        tag = elem.tag
        if not isinstance(tag, str):
            continue
        # Strip any XML namespace, e.g. "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
        local_name = tag.rsplit("}", 1)[-1]
        if local_name != "loc":
            continue
        address = (elem.text or "").strip()
        if not address:
            continue
        if address.startswith(INTERNAL_PREFIX):
            internal += 1
        else:
            external += 1

    log("info", "Sitemap parsed", internal=internal, external=external)
    return {"internal": internal, "external": external}
