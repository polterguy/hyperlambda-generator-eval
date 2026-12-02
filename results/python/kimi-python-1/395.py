import xml.etree.ElementTree as ET

import requests

from runtime import HttpError


def _local_name(tag):
    """Return the namespace-free local name of an XML tag."""
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "missing or invalid mandatory argument: url")
    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise HttpError(400, "invalid url: must be an http or https address")

    try:
        resp = requests.get(url, timeout=30, headers={"User-Agent": "sitemap-fetcher/1.0"})
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, "could not download sitemap: {}".format(exc))

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(400, "could not parse sitemap XML: {}".format(exc))

    if _local_name(root.tag) != "urlset":
        raise HttpError(400, "sitemap root element is not a urlset")

    locations = []
    for url_el in root:
        if _local_name(url_el.tag) != "url":
            continue
        for child in url_el:
            if _local_name(child.tag) == "loc":
                locations.append(child.text or "")
                break

    return locations
