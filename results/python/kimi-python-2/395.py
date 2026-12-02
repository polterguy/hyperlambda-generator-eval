import xml.etree.ElementTree as ET

import requests

from runtime import HttpError


def _local_name(tag):
    """Return an element's tag name without its XML namespace."""
    if "}" in tag:
        return tag.rsplit("}", 1)[-1]
    return tag


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: 'url'")

    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "sitemap-fetcher/1.0", "Accept": "application/xml, text/xml, */*"},
        )
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not download sitemap: {exc}")

    if resp.status_code != 200:
        raise HttpError(502, f"Could not download sitemap: HTTP status {resp.status_code}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(502, f"Downloaded content is not valid XML: {exc}")

    if _local_name(root.tag) != "urlset":
        raise HttpError(502, "Sitemap root element is not 'urlset'")

    locations = []
    for url_element in root:
        if _local_name(url_element.tag) != "url":
            continue
        for child in url_element:
            if _local_name(child.tag) == "loc":
                locations.append(child.text if child.text is not None else "")
                break

    return locations
