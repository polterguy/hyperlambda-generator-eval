from urllib.parse import urlsplit

import requests
from lxml import etree

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, '"url" must be a non-empty string.')

    url = url.strip()
    parsed_url = urlsplit(url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise HttpError(400, '"url" must be an HTTP or HTTPS address.')

    def download_and_parse(address):
        try:
            result = requests.get(address, timeout=30)
            result.raise_for_status()
            parser = etree.XMLParser(resolve_entities=False, no_network=True)
            return etree.fromstring(result.content, parser=parser)
        except requests.RequestException:
            raise HttpError(502, "Could not download a sitemap.")
        except (etree.XMLSyntaxError, ValueError):
            raise HttpError(502, "Could not parse a sitemap as XML.")

    def local_name(element):
        if not isinstance(element.tag, str):
            return ""
        return etree.QName(element).localname

    def child_text(element, name):
        for child in element:
            if local_name(child) == name:
                return "".join(child.itertext()).strip()
        return ""

    root = download_and_parse(url)
    root_name = local_name(root)
    addresses = []

    if root_name == "urlset":
        for entry in root:
            if local_name(entry) == "url":
                address = child_text(entry, "loc")
                if address:
                    addresses.append(address)
    elif root_name == "sitemapindex":
        for entry in root:
            if local_name(entry) != "sitemap":
                continue
            sitemap_url = child_text(entry, "loc")
            if not sitemap_url:
                continue

            sitemap_root = download_and_parse(sitemap_url)
            if local_name(sitemap_root) != "urlset":
                raise HttpError(502, "A referenced sitemap is not a URL set.")

            for page in sitemap_root:
                if local_name(page) == "url":
                    address = child_text(page, "loc")
                    if address:
                        addresses.append(address)
    else:
        raise HttpError(502, "The document is not a sitemap index or URL set.")

    return addresses
