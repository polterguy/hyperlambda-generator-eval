import gzip
import xml.etree.ElementTree as ET

import requests

from runtime import HttpError, path, virtual, db_path, log

USER_AGENT = "Mozilla/5.0 (compatible; sitemap-reader/1.0)"


def _fetch_xml(url):
    """Download a URL and parse its body as XML, transparently handling
    gzip-compressed bodies."""
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": "application/xml, text/xml, */*"},
            timeout=30,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"failed to download {url}: {exc}")

    content = resp.content
    if content[:2] == b"\x1f\x8b":
        try:
            content = gzip.decompress(content)
        except OSError:
            pass

    try:
        return ET.fromstring(content)
    except ET.ParseError as exc:
        raise HttpError(502, f"invalid XML received from {url}: {exc}")


def _loc_text(element):
    loc = element.find("{*}loc")
    if loc is not None and loc.text:
        text = loc.text.strip()
        if text:
            return text
    return None


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "argument 'url' is required and must be a non-empty string")
    url = url.strip()

    index_root = _fetch_xml(url)

    sitemap_urls = []
    for sitemap in index_root.findall("{*}sitemap"):
        loc = _loc_text(sitemap)
        if loc:
            sitemap_urls.append(loc)

    log("info", "parsed sitemap index", index=url, sitemaps=len(sitemap_urls))

    pages = []
    for sitemap_url in sitemap_urls:
        sitemap_root = _fetch_xml(sitemap_url)
        for url_el in sitemap_root.findall("{*}url"):
            loc = _loc_text(url_el)
            if loc:
                pages.append(loc)

    return pages
