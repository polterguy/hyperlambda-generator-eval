import gzip
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def _valid_url(value):
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def _download(url):
    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
        return result.content
    except requests.RequestException as exc:
        raise HttpError(502, f"Unable to download {url}: {exc}") from exc


def _parse_xml(data, url):
    try:
        if data.startswith(b"\x1f\x8b"):
            data = gzip.decompress(data)
        return ET.fromstring(data)
    except (ET.ParseError, OSError, EOFError) as exc:
        raise HttpError(502, f"Unable to parse sitemap {url}") from exc


def _local_name(element):
    return element.tag.rsplit("}", 1)[-1]


def _direct_child_text(element, name):
    for child in element:
        if _local_name(child) == name:
            return (child.text or "").strip()
    return None


def handle(args, request, response):
    url = args.get("url")
    if not _valid_url(url):
        raise HttpError(400, "A valid HTTP or HTTPS url is required")

    index_root = _parse_xml(_download(url.strip()), url.strip())
    sitemap_urls = []

    for element in index_root:
        if _local_name(element) == "sitemap":
            loc = _direct_child_text(element, "loc")
            if loc:
                sitemap_urls.append(loc)

    page_urls = []
    for sitemap_url in sitemap_urls:
        root = _parse_xml(_download(sitemap_url), sitemap_url)
        for element in root:
            if _local_name(element) == "url":
                loc = _direct_child_text(element, "loc")
                if loc:
                    page_urls.append(loc)

    pages = []
    for page_url in page_urls:
        html = _download(page_url)
        soup = BeautifulSoup(html, "lxml")
        title = soup.find("title")
        pages.append({
            "url": page_url,
            "title": title.get_text() if title else "",
        })

    return pages
