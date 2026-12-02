import gzip
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; sitemap-index-crawler/1.0)",
    "Accept": "*/*",
}
TIMEOUT = 30


def _local_name(tag):
    return tag.rsplit("}", 1)[-1]


def _fetch(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "failed to download %s: %s" % (url, exc))
    content = resp.content
    if content[:2] == b"\x1f\x8b":
        try:
            content = gzip.decompress(content)
        except OSError as exc:
            raise HttpError(502, "failed to decompress %s: %s" % (url, exc))
    return content


def _extract_locs(content, parent_tag, source_url):
    try:
        root = ET.fromstring(content)
    except ET.ParseError as exc:
        raise HttpError(502, "invalid XML in %s: %s" % (source_url, exc))
    locs = []
    for element in root:
        if _local_name(element.tag) != parent_tag:
            continue
        for child in element:
            if _local_name(child.tag) == "loc" and child.text and child.text.strip():
                locs.append(child.text.strip())
                break
    return locs


def handle(args, request, response):
    url = args.get("url") if isinstance(args, dict) else None
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, 'mandatory argument "url" is missing or is not a valid string')
    url = url.strip()

    index_content = _fetch(url)
    sitemap_urls = _extract_locs(index_content, "sitemap", url)

    pages = []
    for sitemap_url in sitemap_urls:
        sitemap_content = _fetch(sitemap_url)
        page_urls = _extract_locs(sitemap_content, "url", sitemap_url)
        for page_url in page_urls:
            page_content = _fetch(page_url)
            soup = BeautifulSoup(page_content, "lxml")
            title = soup.title.get_text().strip() if soup.title is not None else ""
            pages.append({"url": page_url, "title": title})

    return pages
