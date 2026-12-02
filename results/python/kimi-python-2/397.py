from runtime import HttpError, path, virtual, db_path, log

import xml.etree.ElementTree as ET

import requests


def _local_name(tag):
    """Return the local part of an XML tag, ignoring any namespace."""
    if not isinstance(tag, str):
        return ""
    if tag.startswith("{"):
        # Clark notation: {namespace-uri}local
        return tag.rsplit("}", 1)[-1]
    if ":" in tag:
        # Prefixed name without namespace expansion
        return tag.rsplit(":", 1)[-1]
    return tag


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing mandatory argument 'url'")

    try:
        resp = requests.get(url.strip(), timeout=30,
                            headers={"User-Agent": "sitemap-fetcher/1.0"})
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, "Failed to download sitemap: %s" % exc)

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(400, "Failed to parse sitemap XML: %s" % exc)

    locs = []
    for elem in root.iter():
        if _local_name(elem.tag) == "loc":
            text = elem.text if elem.text is not None else ""
            locs.append(text.strip())

    return locs
