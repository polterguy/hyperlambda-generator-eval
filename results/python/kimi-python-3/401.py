import gzip
import xml.etree.ElementTree as ET

import requests

from runtime import HttpError, path, virtual, db_path, log

_USER_AGENT = "sitemap-collector/1.0"
_TIMEOUT = 30


def _local_name(tag):
    """Return the local part of an XML tag, ignoring any namespace."""
    return tag.rsplit("}", 1)[-1]


def _fetch_xml(url):
    """Download a URL and parse its body as an XML document."""
    try:
        resp = requests.get(
            url,
            timeout=_TIMEOUT,
            headers={"User-Agent": _USER_AGENT, "Accept": "application/xml, text/xml, */*"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, f'could not download "{url}": {exc}')

    content = resp.content
    # Transparently handle gzip-compressed sitemaps served without
    # a Content-Encoding header.
    if content[:2] == b"\x1f\x8b":
        try:
            content = gzip.decompress(content)
        except OSError as exc:
            raise HttpError(400, f'could not decompress "{url}": {exc}')

    try:
        return ET.fromstring(content)
    except ET.ParseError as exc:
        raise HttpError(400, f'could not parse XML from "{url}": {exc}')


def _child_loc(element):
    """Return the stripped text of the first direct [loc] child, or None."""
    for child in element:
        if _local_name(child.tag) == "loc":
            if child.text and child.text.strip():
                return child.text.strip()
            return None
    return None


def _collect_from_urlset(root):
    """Collect the [loc] addresses of every [url] element in a [urlset]."""
    addresses = []
    for url_el in root:
        if _local_name(url_el.tag) != "url":
            continue
        loc = _child_loc(url_el)
        if loc is not None:
            addresses.append(loc)
    return addresses


def handle(args, request, response):
    url = args.get("url")
    if url is None:
        raise HttpError(400, 'mandatory argument "url" is missing')
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, 'mandatory argument "url" must be a non-empty string')
    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        raise HttpError(400, 'argument "url" must be an http(s) URL')

    root = _fetch_xml(url)
    root_name = _local_name(root.tag)

    if root_name == "urlset":
        return _collect_from_urlset(root)

    if root_name == "sitemapindex":
        addresses = []
        for sitemap_el in root:
            if _local_name(sitemap_el.tag) != "sitemap":
                continue
            loc = _child_loc(sitemap_el)
            if loc is None:
                continue
            sub_root = _fetch_xml(loc)
            if _local_name(sub_root.tag) == "urlset":
                addresses.extend(_collect_from_urlset(sub_root))
            else:
                log("info", "skipping nested sitemap with unexpected root",
                    url=loc, root=_local_name(sub_root.tag))
        return addresses

    raise HttpError(400, f'unexpected root element "{root_name}", expected "sitemapindex" or "urlset"')
