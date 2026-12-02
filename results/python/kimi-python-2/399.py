import xml.etree.ElementTree as ET

import requests

from runtime import HttpError, log


def _local_name(tag):
    """Return the local part of an XML tag, ignoring any namespace."""
    if isinstance(tag, str) and "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def handle(args, request, response):
    url = args.get("url") if isinstance(args, dict) else None
    if url is None:
        raise HttpError(400, "Missing mandatory argument: url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Invalid argument: url must be a non-empty string")
    url = url.strip()

    try:
        resp = requests.get(url, timeout=30, headers={"User-Agent": "sitemap-index-reader/1.0"})
    except requests.RequestException as exc:
        log("error", "Failed to download sitemap index", url=url, error=str(exc))
        raise HttpError(400, f"Could not download the sitemap index: {exc}")

    if resp.status_code != 200:
        raise HttpError(400, f"Could not download the sitemap index: HTTP {resp.status_code}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(400, f"The downloaded document is not valid XML: {exc}")

    if _local_name(root.tag) != "sitemapindex":
        raise HttpError(400, "The XML document is not a sitemap index (root element is not sitemapindex)")

    locations = []
    for sitemap in root:
        if _local_name(sitemap.tag) != "sitemap":
            continue
        for child in sitemap:
            if _local_name(child.tag) == "loc":
                locations.append((child.text or "").strip())
                break

    return locations
