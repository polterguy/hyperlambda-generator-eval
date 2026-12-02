from runtime import HttpError

import requests
from lxml import etree

USER_AGENT = "Mozilla/5.0 (compatible; SitemapCollector/1.0)"
TIMEOUT = 30


def localname(tag):
    if isinstance(tag, str) and "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def fetch_root(url):
    try:
        resp = requests.get(
            url,
            timeout=TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, f"Failed to download sitemap at {url}: {exc}")
    try:
        return etree.fromstring(resp.content)
    except etree.XMLSyntaxError as exc:
        raise HttpError(400, f"Document at {url} is not valid XML: {exc}")


def child_text(element, name):
    for child in element:
        if localname(child.tag) == name and child.text:
            return child.text.strip()
    return None


def collect_from_urlset(root):
    addresses = []
    for element in root:
        if localname(element.tag) == "url":
            loc = child_text(element, "loc")
            if loc:
                addresses.append(loc)
    return addresses


def collect_from_sitemapindex(root):
    addresses = []
    for element in root:
        if localname(element.tag) == "sitemap":
            loc = child_text(element, "loc")
            if loc:
                child_root = fetch_root(loc)
                if localname(child_root.tag) == "urlset":
                    addresses.extend(collect_from_urlset(child_root))
                elif localname(child_root.tag) == "sitemapindex":
                    addresses.extend(collect_from_sitemapindex(child_root))
    return addresses


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, 'Mandatory argument "url" is missing or invalid.')
    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise HttpError(400, 'Argument "url" must be an http(s) address.')

    root = fetch_root(url)
    root_name = localname(root.tag)

    if root_name == "sitemapindex":
        return collect_from_sitemapindex(root)
    if root_name == "urlset":
        return collect_from_urlset(root)

    raise HttpError(
        400,
        f'Document at {url} has root element "{root_name}", '
        'expected "sitemapindex" or "urlset".',
    )
