from urllib.parse import urljoin, urlparse
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def _download(url):
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.content
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download {url}: {exc}") from exc


def _parse_xml(content, url):
    try:
        return ET.fromstring(content)
    except ET.ParseError as exc:
        raise HttpError(502, f"Invalid XML from {url}") from exc


def _local_name(tag):
    return tag.rsplit("}", 1)[-1]


def _child_text(element, name):
    for child in element:
        if _local_name(child.tag) == name and child.text:
            return child.text.strip()
    return None


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A non-empty url argument is required")

    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "url must be an HTTP or HTTPS address")

    index_root = _parse_xml(_download(url), url)
    sitemap_urls = []
    for element in index_root.iter():
        if _local_name(element.tag) == "sitemap":
            loc = _child_text(element, "loc")
            if loc:
                sitemap_urls.append(urljoin(url, loc))

    pages = []
    for sitemap_url in sitemap_urls:
        sitemap_root = _parse_xml(_download(sitemap_url), sitemap_url)
        page_urls = []
        for element in sitemap_root.iter():
            if _local_name(element.tag) == "loc" and element.text:
                page_urls.append(urljoin(sitemap_url, element.text.strip()))

        for page_url in page_urls:
            html = _download(page_url)
            soup = BeautifulSoup(html, "html.parser")
            title_element = soup.find("title")
            title = title_element.get_text() if title_element else ""
            pages.append({"url": page_url, "title": title})

    return pages
