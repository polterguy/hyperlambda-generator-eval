import xml.etree.ElementTree as ET

import requests

from runtime import HttpError

_TIMEOUT = 30
_HEADERS = {"User-Agent": "sitemap-collector/1.0"}


def _local(tag):
    """Return the local part of a possibly namespaced XML tag."""
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _fetch_root(url):
    """Download an XML document and return its root element."""
    try:
        resp = requests.get(url, timeout=_TIMEOUT, headers=_HEADERS)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"failed to download {url}: {exc}")
    try:
        return ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(502, f"failed to parse XML from {url}: {exc}")


def _child_text(element, name):
    """Return the text of the first direct child with the given local name."""
    for child in element:
        if _local(child.tag) == name:
            return child.text
    return None


def _collect_urls(urlset_root):
    """Collect the loc texts of the url elements of a urlset document."""
    addresses = []
    for url_el in urlset_root:
        if _local(url_el.tag) != "url":
            continue
        loc = _child_text(url_el, "loc")
        if loc and loc.strip():
            addresses.append(loc.strip())
    return addresses


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, 'mandatory argument "url" must be a non-empty string')
    url = url.strip()

    root = _fetch_root(url)
    root_name = _local(root.tag)

    if root_name == "urlset":
        return _collect_urls(root)

    if root_name == "sitemapindex":
        addresses = []
        for sitemap_el in root:
            if _local(sitemap_el.tag) != "sitemap":
                continue
            loc = _child_text(sitemap_el, "loc")
            if not loc or not loc.strip():
                continue
            sub_root = _fetch_root(loc.strip())
            if _local(sub_root.tag) == "urlset":
                addresses.extend(_collect_urls(sub_root))
        return addresses

    raise HttpError(
        400,
        f'unexpected root element "{root_name}": expected "sitemapindex" or "urlset"',
    )
