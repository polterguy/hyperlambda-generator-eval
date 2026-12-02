import urllib.parse
import xml.etree.ElementTree as ET

import requests

from runtime import HttpError, path, virtual, db_path, log


def _local_name(tag):
    """Return the local part of an XML tag, ignoring any namespace."""
    return tag.rsplit("}", 1)[-1]


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "missing or invalid mandatory argument: url")

    url = url.strip()
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "invalid url: must be an absolute http(s) URL")

    try:
        resp = requests.get(url, timeout=30, headers={"User-Agent": "sitemap-fetcher/1.0"})
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "failed to download sitemap: {}".format(exc))

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError:
        raise HttpError(422, "downloaded content is not valid XML")

    if _local_name(root.tag) != "urlset":
        raise HttpError(422, "XML document root is not a urlset element")

    locations = []
    for url_el in root:
        if _local_name(url_el.tag) != "url":
            continue
        for loc_el in url_el:
            if _local_name(loc_el.tag) == "loc":
                locations.append((loc_el.text or "").strip())

    log("info", "sitemap parsed", url=url, count=len(locations))
    return locations
