import requests
import xml.etree.ElementTree as ET

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A non-empty string 'url' is required.")

    try:
        result = requests.get(url.strip(), timeout=30)
        result.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not download sitemap: {exc}")

    try:
        root = ET.fromstring(result.content)
    except ET.ParseError:
        raise HttpError(502, "The downloaded document is not valid XML.")

    locs = []
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] == "loc":
            locs.append("".join(element.itertext()).strip())

    return locs
