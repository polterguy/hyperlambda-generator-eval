import gzip
import io
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup
from lxml import etree

from runtime import HttpError


MAX_DOCUMENT_BYTES = 52_428_800


def validate_url(value, status, message):
    if not isinstance(value, str) or not value or any(
        char.isspace() or ord(char) < 32 for char in value
    ):
        raise HttpError(status, message)

    try:
        parts = urlsplit(value)
        parts.port
        valid = (
            parts.scheme in {"http", "https"}
            and bool(parts.hostname)
            and parts.username is None
            and parts.password is None
        )
    except ValueError:
        valid = False

    if not valid:
        raise HttpError(status, message)
    return value


def download(session, url):
    try:
        with session.get(url, timeout=(5, 20), stream=True) as upstream:
            upstream.raise_for_status()
            data = bytearray()
            for chunk in upstream.iter_content(chunk_size=65_536):
                if len(data) + len(chunk) > MAX_DOCUMENT_BYTES:
                    raise HttpError(502, "An upstream document is too large.")
                data.extend(chunk)
            return bytes(data)
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download an upstream document.") from exc


def parse_sitemap(data, expected_root):
    if data.startswith(b"\x1f\x8b"):
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as compressed:
                data = compressed.read(MAX_DOCUMENT_BYTES + 1)
        except (OSError, EOFError) as exc:
            raise HttpError(502, "Invalid gzip-compressed sitemap.") from exc
        if len(data) > MAX_DOCUMENT_BYTES:
            raise HttpError(502, "An upstream sitemap is too large.")

    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        root = etree.fromstring(data, parser)
    except etree.XMLSyntaxError as exc:
        raise HttpError(502, "An upstream sitemap contains invalid XML.") from exc

    name = etree.QName(root)
    if name.localname != expected_root or root.getroottree().docinfo.doctype:
        raise HttpError(502, f"Expected an XML {expected_root} document without a DTD.")
    return root, name.namespace


def locations(root, namespace, entry_name):
    prefix = f"{{{namespace}}}" if namespace else ""
    for entry in root.iterchildren(tag=prefix + entry_name):
        for loc in entry.iterchildren(tag=prefix + "loc"):
            yield validate_url(
                (loc.text or "").strip(), 502, "A sitemap contains an invalid URL."
            )


def handle(args, request, response):
    index_url = validate_url(
        args.get("url"), 400, "url is required and must be an HTTP or HTTPS URL."
    )
    pages = []
    with requests.Session() as session:
        index, index_namespace = parse_sitemap(download(session, index_url), "sitemapindex")
        for sitemap_url in locations(index, index_namespace, "sitemap"):
            sitemap, sitemap_namespace = parse_sitemap(download(session, sitemap_url), "urlset")
            for page_url in locations(sitemap, sitemap_namespace, "url"):
                html = BeautifulSoup(download(session, page_url), "html.parser")
                title = html.find("title")
                pages.append({
                    "url": page_url,
                    "title": title.get_text().strip() if title is not None else "",
                })
    return pages
