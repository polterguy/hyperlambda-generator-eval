import gzip
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

import requests
from runtime import HttpError


def _local_name(tag):
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _parse_xml(content):
    if content.startswith(b"\x1f\x8b"):
        content = gzip.decompress(content)
    return ET.fromstring(content)


def _direct_loc(element):
    for child in element:
        if _local_name(child.tag) == "loc" and child.text:
            value = child.text.strip()
            if value:
                yield value


def _download(url):
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.content
    except requests.RequestException:
        raise HttpError(502, "Unable to download sitemap")


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url is required")

    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "A valid HTTP or HTTPS url is required")

    try:
        index = _parse_xml(_download(url))
    except HttpError:
        raise
    except (ET.ParseError, gzip.BadGzipFile, OSError, EOFError):
        raise HttpError(502, "Unable to parse sitemap index")

    sitemap_urls = []
    for element in index.iter():
        if _local_name(element.tag) == "sitemap":
            sitemap_urls.extend(_direct_loc(element))

    pages = []
    for sitemap_url in sitemap_urls:
        try:
            sitemap = _parse_xml(_download(sitemap_url))
        except HttpError:
            raise
        except (ET.ParseError, gzip.BadGzipFile, OSError, EOFError):
            raise HttpError(502, "Unable to parse sitemap")

        for element in sitemap.iter():
            if _local_name(element.tag) == "url":
                pages.extend(_direct_loc(element))

    return pages
