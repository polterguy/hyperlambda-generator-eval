import xml.etree.ElementTree as ET

import requests

from runtime import HttpError


def _fetch(url):
    """Download a URL and return its body, raising a 4xx on failure."""
    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "sitemap-fetcher/1.0"},
        )
        resp.raise_for_status()
        return resp.content
    except requests.RequestException as exc:
        raise HttpError(400, f"Could not download '{url}': {exc}")


def _parse(xml_bytes, url):
    """Parse XML bytes, raising a 4xx if the document is not valid XML."""
    try:
        return ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        raise HttpError(400, f"Invalid XML at '{url}': {exc}")


def _locs(root, parent_tag):
    """Return the text of the <loc> children of every <parent_tag> child."""
    out = []
    for parent in root.findall(f"{{*}}{parent_tag}"):
        loc = parent.find("{*}loc")
        if loc is not None and loc.text:
            out.append(loc.text.strip())
    return out


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: url")

    # Download and parse the sitemap index.
    index_root = _parse(_fetch(url), url)
    sitemap_urls = _locs(index_root, "sitemap")

    # Download and parse every referenced sitemap, collecting page URLs in order.
    pages = []
    for sitemap_url in sitemap_urls:
        sitemap_root = _parse(_fetch(sitemap_url), sitemap_url)
        pages.extend(_locs(sitemap_root, "url"))

    return pages
