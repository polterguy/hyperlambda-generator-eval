import xml.etree.ElementTree as ET
from urllib.parse import urlparse

import requests
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url argument is required")

    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "url must be an absolute HTTP or HTTPS address")

    def download_xml(address):
        try:
            result = requests.get(address, timeout=30)
            result.raise_for_status()
            return ET.fromstring(result.content)
        except requests.RequestException:
            raise HttpError(502, "Could not download sitemap")
        except ET.ParseError:
            raise HttpError(502, "Could not parse sitemap XML")

    def local_name(element):
        return element.tag.rsplit("}", 1)[-1]

    def child_loc(element):
        for child in element:
            if local_name(child) == "loc" and child.text:
                value = child.text.strip()
                if value:
                    return value
        return None

    index_root = download_xml(url)
    sitemap_urls = [
        location
        for element in index_root.iter()
        if local_name(element) == "sitemap"
        for location in [child_loc(element)]
        if location
    ]

    pages = []
    for sitemap_url in sitemap_urls:
        sitemap_root = download_xml(sitemap_url)
        for element in sitemap_root.iter():
            if local_name(element) == "url":
                location = child_loc(element)
                if location:
                    pages.append(location)

    return pages
