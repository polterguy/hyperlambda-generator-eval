from runtime import HttpError, path, virtual, db_path, log

import requests
import xml.etree.ElementTree as ET


def _local_name(tag):
    """Return the tag name without any XML namespace prefix."""
    if isinstance(tag, str):
        return tag.rsplit("}", 1)[-1]
    return ""


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: url")

    try:
        resp = requests.get(url.strip(), timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, f"Could not download sitemap: {exc}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(400, f"Response is not valid XML: {exc}")

    pages = 0
    secure = 0
    for elem in root.iter():
        if _local_name(elem.tag) != "url":
            continue
        pages += 1
        for child in elem:
            if _local_name(child.tag) == "loc":
                if child.text and child.text.strip().startswith("https://"):
                    secure += 1
                break

    log("info", "Sitemap parsed", url=url, pages=pages, secure=secure)
    return {"pages": pages, "secure": secure}
