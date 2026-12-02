import gzip

import requests
from lxml import etree

from runtime import HttpError, path, virtual, db_path, log

_TIMEOUT = 30
_USER_AGENT = "sitemap-harvester/1.0"
_XML_PARSER = etree.XMLParser(
    resolve_entities=False,
    no_network=True,
    load_dtd=False,
    recover=False,
    huge_tree=True,
)


def _local_name(tag):
    """Return the namespace-free local name of an XML tag."""
    if not isinstance(tag, str):
        return ""
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _download(url):
    try:
        resp = requests.get(
            url,
            timeout=_TIMEOUT,
            headers={"User-Agent": _USER_AGENT, "Accept": "application/xml, text/xml, */*"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, "could not download sitemap from %r: %s" % (url, exc))
    data = resp.content
    # Transparently unwrap gzip-compressed sitemaps (e.g. *.xml.gz).
    if data[:2] == b"\x1f\x8b":
        try:
            data = gzip.decompress(data)
        except OSError:
            pass
    return data


def _parse_xml(data, source_url):
    try:
        return etree.fromstring(data, parser=_XML_PARSER)
    except (etree.XMLSyntaxError, ValueError) as exc:
        raise HttpError(400, "invalid XML sitemap from %r: %s" % (source_url, exc))


def _child_locs(element):
    """Yield the text of every direct <loc> child of the given element."""
    for child in element:
        if _local_name(child.tag) == "loc" and child.text and child.text.strip():
            yield child.text.strip()


def handle(args, request, response):
    url = args.get("url") if isinstance(args, dict) else None
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "mandatory string argument [url] is missing or invalid")
    url = url.strip()

    log("info", "fetching sitemap index", url=url)
    index_root = _parse_xml(_download(url), url)

    # Collect the sitemap addresses from the index's [sitemap] elements, in order.
    sitemap_urls = []
    for element in index_root.iter():
        if _local_name(element.tag) == "sitemap":
            for loc in _child_locs(element):
                sitemap_urls.append(loc)
                break

    # Download each sitemap and collect its [url] elements' [loc] values, in order.
    pages = []
    for sitemap_url in sitemap_urls:
        log("info", "fetching sitemap", url=sitemap_url)
        root = _parse_xml(_download(sitemap_url), sitemap_url)
        for element in root.iter():
            if _local_name(element.tag) == "url":
                for loc in _child_locs(element):
                    pages.append(loc)
                    break

    log("info", "sitemap harvest complete", sitemaps=len(sitemap_urls), pages=len(pages))
    return pages
