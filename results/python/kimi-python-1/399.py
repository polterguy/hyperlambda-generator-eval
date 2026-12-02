import xml.etree.ElementTree as ET

import requests

from runtime import HttpError


def _local_name(tag):
    """Return the local part of an XML tag, ignoring any namespace."""
    if isinstance(tag, str) and "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: url")

    try:
        http_response = requests.get(
            url.strip(),
            timeout=30,
            headers={"User-Agent": "sitemap-index-fetcher/1.0"},
        )
        http_response.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download sitemap index: {exc}")

    try:
        root = ET.fromstring(http_response.content)
    except ET.ParseError as exc:
        raise HttpError(422, f"Response is not valid XML: {exc}")

    if _local_name(root.tag) != "sitemapindex":
        raise HttpError(
            422,
            f"Expected a <sitemapindex> root element, got <{_local_name(root.tag)}>",
        )

    locations = []
    for sitemap in root:
        if _local_name(sitemap.tag) != "sitemap":
            continue
        for child in sitemap:
            if _local_name(child.tag) == "loc":
                locations.append((child.text or "").strip())
                break

    return locations
