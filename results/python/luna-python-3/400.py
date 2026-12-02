from urllib.parse import urlparse
import xml.etree.ElementTree as ET

import requests
from runtime import HttpError


def _parse_xml(content):
    try:
        return ET.fromstring(content)
    except ET.ParseError as exc:
        raise HttpError(502, "A sitemap contained invalid XML.") from exc


def _local_name(tag):
    return tag.rsplit("}", 1)[-1]


def _child_loc(element):
    for child in element:
        if _local_name(child.tag) == "loc" and child.text:
            return child.text.strip()
    return None


def _download(url):
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.content
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download a sitemap.") from exc


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "The url argument is required and must be a non-empty string.")

    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "The url argument must be an HTTP or HTTPS URL.")

    root = _parse_xml(_download(url))
    sitemap_urls = [
        loc
        for element in root
        if _local_name(element.tag) == "sitemap"
        for loc in [_child_loc(element)]
        if loc
    ]

    page_urls = []
    for sitemap_url in sitemap_urls:
        sitemap_root = _parse_xml(_download(sitemap_url))
        for element in sitemap_root:
            if _local_name(element.tag) == "url":
                loc = _child_loc(element)
                if loc:
                    page_urls.append(loc)

    return page_urls
