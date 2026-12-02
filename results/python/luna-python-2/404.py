import xml.etree.ElementTree as ET
from urllib.parse import urlparse

import requests

from runtime import HttpError, path, virtual, db_path, log


def _local_name(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A non-empty url string is required.")

    url = url.strip()
    parsed_url = urlparse(url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.")

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the sitemap.")

    try:
        root = ET.fromstring(result.content)
    except ET.ParseError:
        raise HttpError(502, "The downloaded document is not valid XML.")

    url_elements = []
    seen = set()
    for pages in root.iter():
        if _local_name(pages.tag) == "pages":
            for element in pages.iter():
                if element is not pages and _local_name(element.tag) == "url":
                    if id(element) not in seen:
                        seen.add(id(element))
                        url_elements.append(element)

    secure = 0
    for element in url_elements:
        loc = next(
            (child for child in element.iter() if _local_name(child.tag) == "loc"),
            None,
        )
        if loc is not None and (loc.text or "").strip().startswith("https://"):
            secure += 1

    return {"pages": len(url_elements), "secure": secure}
