import gzip

import requests
from bs4 import BeautifulSoup
from lxml import etree

from runtime import HttpError, log

USER_AGENT = "Mozilla/5.0 (compatible; SitemapTitleFetcher/1.0)"
TIMEOUT = 30
MAX_NESTED_INDEX_DEPTH = 5


def _localname(element):
    tag = getattr(element, "tag", None)
    if not isinstance(tag, str):
        return None
    return etree.QName(tag).localname


def _fetch(session, url):
    try:
        resp = session.get(url, timeout=TIMEOUT, allow_redirects=True)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "failed to download %s: %s" % (url, exc))
    content = resp.content
    if content[:2] == b"\x1f\x8b":
        try:
            content = gzip.decompress(content)
        except OSError:
            pass
    return content


def _parse_xml(content, url):
    parser = etree.XMLParser(recover=True, resolve_entities=False, no_network=True)
    try:
        root = etree.fromstring(content, parser=parser)
    except (etree.XMLSyntaxError, ValueError) as exc:
        raise HttpError(502, "failed to parse XML sitemap at %s: %s" % (url, exc))
    if root is None:
        raise HttpError(502, "failed to parse XML sitemap at %s: empty document" % url)
    return root


def _child_locs(element, container_name):
    urls = []
    for container in element.iter():
        if _localname(container) != container_name:
            continue
        for child in container:
            if _localname(child) == "loc" and child.text and child.text.strip():
                urls.append(child.text.strip())
                break
    return urls


def _page_urls(session, sitemap_url, depth=0):
    root = _parse_xml(_fetch(session, sitemap_url), sitemap_url)
    if _localname(root) == "sitemapindex":
        if depth >= MAX_NESTED_INDEX_DEPTH:
            return []
        urls = []
        for nested in _child_locs(root, "sitemap"):
            urls.extend(_page_urls(session, nested, depth + 1))
        return urls
    return _child_locs(root, "url")


def _page_title(content):
    soup = BeautifulSoup(content, "lxml")
    if soup.title is None:
        return ""
    return soup.title.get_text(strip=True)


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "missing or invalid mandatory argument: url")
    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        raise HttpError(400, "invalid url: must be an http(s) address")

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    page_urls = _page_urls(session, url)
    log("info", "resolved sitemap index", url=url, page_count=len(page_urls))

    result = []
    for page_url in page_urls:
        content = _fetch(session, page_url)
        result.append({"url": page_url, "title": _page_title(content)})
    return result
