import xml.etree.ElementTree as ET

import requests
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A non-empty string argument 'url' is required.")

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download the sitemap.") from exc

    try:
        root = ET.fromstring(result.content)
    except ET.ParseError as exc:
        raise HttpError(502, "The response is not valid XML.") from exc

    def local_name(tag):
        return tag.rsplit("}", 1)[-1]

    pages = 0
    secure = 0
    for element in root.iter():
        if local_name(element.tag) != "url":
            continue
        pages += 1
        if any(
            local_name(child.tag) == "loc"
            and child.text is not None
            and child.text.strip().startswith("https://")
            for child in element
        ):
            secure += 1

    return {"pages": pages, "secure": secure}
