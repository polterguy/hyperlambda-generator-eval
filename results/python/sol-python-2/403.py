from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup
from lxml import etree

from runtime import HttpError


def _validate_url(value, status, message):
    if not isinstance(value, str) or not value.strip():
        raise HttpError(status, message)
    value = value.strip()
    try:
        parts = urlsplit(value)
        if (
            parts.scheme not in ("http", "https")
            or not parts.hostname
            or parts.username is not None
            or any(ord(char) < 32 or ord(char) == 127 for char in value)
        ):
            raise ValueError
        _ = parts.port
    except ValueError:
        raise HttpError(status, message) from None
    return value


def _download(session, url):
    try:
        with session.get(url, timeout=(5, 20)) as result:
            result.raise_for_status()
            return result.content, result.url
    except requests.RequestException:
        raise HttpError(502, "Could not download a sitemap or page.") from None


def _read_xml(session, url, expected_root):
    content, final_url = _download(session, url)
    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        root = etree.fromstring(content, parser=parser)
    except etree.XMLSyntaxError:
        raise HttpError(502, "A sitemap response contained invalid XML.") from None

    name = etree.QName(root)
    if name.localname != expected_root:
        raise HttpError(502, f"Expected a {expected_root} XML document.")
    prefix = f"{{{name.namespace}}}" if name.namespace else ""
    return root, final_url, prefix


def _location(element, base_url):
    if element is None or not element.text or not element.text.strip():
        raise HttpError(502, "A sitemap location is missing or empty.")
    try:
        url = urljoin(base_url, element.text.strip())
    except ValueError:
        raise HttpError(502, "A sitemap contains an invalid URL.") from None
    return _validate_url(url, 502, "A sitemap contains an invalid HTTP or HTTPS URL.")


def handle(args, request, response):
    index_url = _validate_url(
        args.get("url"), 400, "url must be an absolute HTTP or HTTPS URL."
    )

    pages = []
    with requests.Session() as session:
        index, index_base, prefix = _read_xml(session, index_url, "sitemapindex")
        for entry in index.iter(f"{prefix}sitemap"):
            sitemap_url = _location(entry.find(f"{prefix}loc"), index_base)
            sitemap, sitemap_base, sitemap_prefix = _read_xml(
                session, sitemap_url, "urlset"
            )
            for loc in sitemap.iter(f"{sitemap_prefix}loc"):
                page_url = _location(loc, sitemap_base)
                content, _ = _download(session, page_url)
                title = BeautifulSoup(content, "html.parser").find("title")
                pages.append({
                    "url": page_url,
                    "title": title.get_text().strip() if title is not None else "",
                })
    return pages
