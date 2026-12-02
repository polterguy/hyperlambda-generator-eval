import xml.etree.ElementTree as ET

import requests
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A non-empty string 'url' is required.")

    try:
        result = requests.get(url.strip(), timeout=20)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap.")

    try:
        root = ET.fromstring(result.content)
    except ET.ParseError:
        raise HttpError(422, "The URL did not return valid XML.")

    def local_name(tag):
        return tag.rsplit("}", 1)[-1]

    pages = 0
    secure = 0

    for element in root.iter():
        if local_name(element.tag) != "url":
            continue
        pages += 1
        for child in element.iter():
            if local_name(child.tag) == "loc":
                address = (child.text or "").strip()
                if address.startswith("https://"):
                    secure += 1
                break

    return {"pages": pages, "secure": secure}
