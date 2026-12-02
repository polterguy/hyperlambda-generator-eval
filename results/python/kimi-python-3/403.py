import gzip
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError

_USER_AGENT = "sitemap-title-fetcher/1.0"
_TIMEOUT = 30


def _fetch(url, failure_status):
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": _USER_AGENT, "Accept": "*/*"},
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(failure_status, f"could not download {url}: {exc}")
    content = resp.content
    if content[:2] == b"\x1f\x8b":
        try:
            content = gzip.decompress(content)
        except OSError as exc:
            raise HttpError(failure_status, f"could not decompress {url}: {exc}")
    return content


def _localname(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _parse_xml(content, url, failure_status):
    try:
        return ET.fromstring(content)
    except ET.ParseError as exc:
        raise HttpError(failure_status, f"could not parse XML from {url}: {exc}")


def _child_locs(root, element_name):
    urls = []
    for element in root.iter():
        if _localname(element.tag) != element_name:
            continue
        for child in element:
            if _localname(child.tag) == "loc" and child.text and child.text.strip():
                urls.append(child.text.strip())
                break
    return urls


def _extract_title(content):
    soup = BeautifulSoup(content, "lxml")
    title = soup.find("title")
    if title is None:
        return ""
    return title.get_text(strip=True)


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "missing mandatory string argument: url")
    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        raise HttpError(400, "url must be an absolute http(s) URL")

    index_root = _parse_xml(_fetch(url, 400), url, 400)

    sitemap_urls = _child_locs(index_root, "sitemap")
    if sitemap_urls:
        page_urls = []
        for sitemap_url in sitemap_urls:
            sitemap_root = _parse_xml(_fetch(sitemap_url, 502), sitemap_url, 502)
            page_urls.extend(_child_locs(sitemap_root, "url"))
    else:
        # Tolerate being pointed directly at a plain urlset sitemap.
        page_urls = _child_locs(index_root, "url")

    pages = []
    for page_url in page_urls:
        content = _fetch(page_url, 502)
        pages.append({"url": page_url, "title": _extract_title(content)})
    return pages
