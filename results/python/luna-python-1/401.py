from xml.etree import ElementTree
from urllib.parse import urljoin, urlparse

import requests
from runtime import HttpError


def _valid_url(value):
    if not isinstance(value, str) or not value.strip():
        return False
    return urlparse(value.strip()).scheme.lower() in ("http", "https")


def _download(url):
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return ElementTree.fromstring(response.content)
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not download sitemap: {exc}") from None
    except ElementTree.ParseError:
        raise HttpError(502, "Sitemap is not valid XML") from None


def _local_name(element):
    return element.tag.rsplit("}", 1)[-1]


def _child_text(element, name):
    for child in element:
        if _local_name(child) == name and child.text:
            value = child.text.strip()
            if value:
                return value
    return None


def _page_addresses(root):
    return [
        value
        for element in root
        if _local_name(element) == "url"
        for value in [_child_text(element, "loc")]
        if value is not None
    ]


def handle(args, request, response):
    url = args.get("url")
    if not _valid_url(url):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL")

    url = url.strip()
    root = _download(url)
    root_name = _local_name(root)

    if root_name == "urlset":
        return _page_addresses(root)

    if root_name == "sitemapindex":
        addresses = []
        for sitemap in root:
            if _local_name(sitemap) != "sitemap":
                continue
            loc = _child_text(sitemap, "loc")
            if not loc:
                continue
            sitemap_url = urljoin(url, loc)
            sitemap_root = _download(sitemap_url)
            if _local_name(sitemap_root) != "urlset":
                raise HttpError(502, "A referenced sitemap is not a urlset")
            addresses.extend(_page_addresses(sitemap_root))
        return addresses

    raise HttpError(502, "XML document root must be sitemapindex or urlset")
