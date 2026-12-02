from runtime import HttpError, path, virtual, db_path, log
import requests
import xml.etree.ElementTree as ET


def _local_name(tag):
    """Return the local part of an XML tag, ignoring any namespace."""
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: url")

    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "sitemap-index-fetcher/1.0"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, f"Could not download the sitemap index: {exc}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(400, f"The downloaded document is not valid XML: {exc}")

    if _local_name(root.tag) != "sitemapindex":
        raise HttpError(400, "The XML document is not a sitemap index")

    locations = []
    for sitemap in root:
        if _local_name(sitemap.tag) != "sitemap":
            continue
        for child in sitemap:
            if _local_name(child.tag) == "loc":
                if child.text and child.text.strip():
                    locations.append(child.text.strip())
                break

    return locations
