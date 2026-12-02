import requests
import xml.etree.ElementTree as ET

from runtime import HttpError


def handle(args, request, response):
    url = "https://crawler-test.com/test_sitemap.xml"

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
        root = ET.fromstring(result.content)
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap")
    except ET.ParseError:
        raise HttpError(502, "Could not parse the sitemap")

    internal = 0
    external = 0

    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "loc":
            continue
        address = (element.text or "").strip()
        if address.startswith("https://crawler-test.com"):
            internal += 1
        else:
            external += 1

    return {"internal": internal, "external": external}
