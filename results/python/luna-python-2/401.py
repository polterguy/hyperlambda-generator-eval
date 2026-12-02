from urllib.parse import urljoin, urlparse

import requests
from lxml import etree

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, '"url" is required and must be a non-empty string')

    def fetch_xml(target):
        parsed = urlparse(target)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise HttpError(400, "Invalid sitemap URL")

        try:
            result = requests.get(target, timeout=30)
            result.raise_for_status()
        except requests.RequestException:
            raise HttpError(502, "Unable to download sitemap")

        try:
            parser = etree.XMLParser(resolve_entities=False, no_network=True)
            return etree.fromstring(result.content, parser=parser)
        except etree.XMLSyntaxError:
            raise HttpError(502, "Unable to parse sitemap XML")

    def local_name(element):
        return etree.QName(element).localname

    def children_named(element, name):
        return [child for child in element if local_name(child) == name]

    def locations(root):
        found = []
        for entry in children_named(root, "url"):
            for loc in children_named(entry, "loc"):
                if loc.text and loc.text.strip():
                    found.append(loc.text.strip())
        return found

    root = fetch_xml(url.strip())
    root_name = local_name(root)

    if root_name == "urlset":
        return locations(root)

    if root_name != "sitemapindex":
        raise HttpError(502, "Unexpected sitemap XML root element")

    addresses = []
    for sitemap in children_named(root, "sitemap"):
        locs = children_named(sitemap, "loc")
        if not locs or not locs[0].text or not locs[0].text.strip():
            continue
        sitemap_url = urljoin(url.strip(), locs[0].text.strip())
        child_root = fetch_xml(sitemap_url)
        addresses.extend(locations(child_root))

    return addresses
