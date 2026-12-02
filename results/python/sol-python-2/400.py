import gzip
import io
from urllib.parse import urljoin, urlsplit

import requests
from lxml import etree

from runtime import HttpError


SITEMAP_NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"
MAX_XML_BYTES = 52_428_800


def _is_http_url(value):
    if not isinstance(value, str) or not value:
        return False
    if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value):
        return False
    try:
        parts = urlsplit(value)
        return (
            parts.scheme in {"http", "https"}
            and bool(parts.hostname)
            and parts.username is None
            and parts.password is None
            and (parts.port is None or 1 <= parts.port <= 65535)
        )
    except ValueError:
        return False


def _fetch_xml(session, url):
    try:
        with session.get(url, stream=True, timeout=(5, 30)) as remote:
            remote.raise_for_status()
            body = bytearray()
            for chunk in remote.iter_content(chunk_size=65_536):
                body.extend(chunk)
                if len(body) > MAX_XML_BYTES:
                    raise HttpError(502, "A sitemap exceeds the download size limit.")
            final_url = remote.url
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download a sitemap document.") from exc

    if body.startswith(b"\x1f\x8b"):
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(body)) as compressed:
                body = compressed.read(MAX_XML_BYTES + 1)
        except (OSError, EOFError, ValueError) as exc:
            raise HttpError(502, "Invalid gzip sitemap document.") from exc
        if len(body) > MAX_XML_BYTES:
            raise HttpError(502, "A sitemap exceeds the uncompressed size limit.")

    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        root = etree.fromstring(bytes(body), parser=parser)
    except etree.XMLSyntaxError as exc:
        raise HttpError(502, "A sitemap document contains invalid XML.") from exc
    if root.getroottree().docinfo.doctype:
        raise HttpError(502, "Sitemap documents must not contain a DOCTYPE.")
    return root, final_url


def _locations(root, root_name, entry_name):
    if root.tag == root_name:
        prefix = ""
    elif root.tag == f"{{{SITEMAP_NAMESPACE}}}{root_name}":
        prefix = f"{{{SITEMAP_NAMESPACE}}}"
    else:
        raise HttpError(502, f"Expected a {root_name} XML document.")

    for entry in root.iterchildren(tag=prefix + entry_name):
        for loc in entry.iterchildren(tag=prefix + "loc"):
            value = (loc.text or "").strip()
            if value:
                yield value


def handle(args, request, response):
    url = args.get("url")
    if not _is_http_url(url):
        raise HttpError(400, "url must be a valid HTTP or HTTPS address.")

    pages = []
    with requests.Session() as session:
        index, index_url = _fetch_xml(session, url)
        for location in _locations(index, "sitemapindex", "sitemap"):
            try:
                sitemap_url = urljoin(index_url, location)
            except ValueError as exc:
                raise HttpError(502, "The index contains an invalid sitemap address.") from exc
            if not _is_http_url(sitemap_url):
                raise HttpError(502, "The index contains an invalid sitemap address.")
            sitemap, _ = _fetch_xml(session, sitemap_url)
            pages.extend(_locations(sitemap, "urlset", "url"))
    return pages
