import gzip
import requests
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from urllib.parse import urlsplit

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url is required.")

    url = url.strip()
    parsed_url = urlsplit(url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise HttpError(400, "A valid HTTP or HTTPS url is required.")

    def download(address):
        try:
            result = requests.get(address, timeout=30)
            result.raise_for_status()
            content = result.content
            if content.startswith(b"\x1f\x8b"):
                content = gzip.decompress(content)
            return content
        except requests.RequestException:
            raise HttpError(502, "Unable to download a sitemap or page.")
        except OSError:
            raise HttpError(502, "Unable to decompress a sitemap.")

    def parse_xml(content):
        try:
            return ET.fromstring(content)
        except ET.ParseError:
            raise HttpError(502, "Unable to parse a sitemap.")

    def local_name(tag):
        return tag.rsplit("}", 1)[-1]

    index_root = parse_xml(download(url))
    sitemap_urls = []
    for element in index_root.iter():
        if local_name(element.tag) == "sitemap":
            for child in element:
                if local_name(child.tag) == "loc" and child.text:
                    sitemap_urls.append(child.text.strip())
                    break

    page_urls = []
    for sitemap_url in sitemap_urls:
        sitemap_root = parse_xml(download(sitemap_url))
        for element in sitemap_root.iter():
            if local_name(element.tag) == "url":
                for child in element:
                    if local_name(child.tag) == "loc" and child.text:
                        page_urls.append(child.text.strip())
                        break

    pages = []
    for page_url in page_urls:
        soup = BeautifulSoup(download(page_url), "html.parser")
        title = soup.find("title")
        pages.append({
            "url": page_url,
            "title": title.get_text().strip() if title else "",
        })

    return pages
