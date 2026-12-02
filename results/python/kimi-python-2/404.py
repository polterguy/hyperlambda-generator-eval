import xml.etree.ElementTree as ET

import requests

from runtime import HttpError


def _local_name(tag):
    """Return the tag name without any XML namespace prefix."""
    if isinstance(tag, str) and "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, 'Missing or invalid mandatory argument: "url"')
    url = url.strip()

    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "sitemap-counter/1.0"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, f"Could not download the sitemap: {exc}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(400, f"Could not parse the sitemap as XML: {exc}")

    pages = 0
    secure = 0
    for elem in root.iter():
        if _local_name(elem.tag) != "url":
            continue
        pages += 1
        for child in elem:
            if _local_name(child.tag) == "loc":
                loc = (child.text or "").strip()
                if loc.startswith("https://"):
                    secure += 1
                break

    return {"pages": pages, "secure": secure}
