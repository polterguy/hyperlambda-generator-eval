import xml.etree.ElementTree as ET

import requests

from runtime import HttpError, path, virtual, db_path, log


def _local_name(tag):
    """Return the local part of an XML tag, ignoring any namespace."""
    if not isinstance(tag, str):
        return ""
    if "}" in tag:  # ElementTree's expanded form: {namespace}local
        return tag.rsplit("}", 1)[-1]
    if ":" in tag:  # raw prefixed form, just in case
        return tag.rsplit(":", 1)[-1]
    return tag


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, 'Missing or invalid mandatory argument: "url"')
    url = url.strip()

    try:
        resp = requests.get(url, timeout=30, headers={"User-Agent": "sitemap-fetcher/1.0"})
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, f"Could not download sitemap from {url!r}: {exc}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(400, f"Downloaded document is not valid XML: {exc}")

    locs = []
    for elem in root.iter():  # iter() walks the tree in document order
        if _local_name(elem.tag) == "loc":
            text = elem.text or ""
            locs.append(text.strip())

    log("info", "Extracted loc elements from sitemap", url=url, count=len(locs))
    return locs
