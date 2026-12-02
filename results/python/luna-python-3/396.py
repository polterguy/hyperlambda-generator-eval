import requests
import xml.etree.ElementTree as ET

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://crawler-test.com/test_sitemap.xml"

    try:
        result = requests.get(url, timeout=20)
        result.raise_for_status()
        root = ET.fromstring(result.content)
    except requests.RequestException as exc:
        log("error", "Failed to download sitemap", error=str(exc))
        raise HttpError(502, "Failed to download sitemap")
    except ET.ParseError as exc:
        log("error", "Failed to parse sitemap XML", error=str(exc))
        raise HttpError(502, "Invalid sitemap XML")

    internal = 0
    external = 0

    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "loc":
            continue
        address = (element.text or "").strip()
        if not address:
            continue
        if address.startswith("https://crawler-test.com"):
            internal += 1
        else:
            external += 1

    return {"internal": internal, "external": external}
