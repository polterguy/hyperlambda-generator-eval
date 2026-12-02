import gzip
import io
import zlib
from urllib.parse import urljoin, urlsplit

import requests
from lxml import etree

from runtime import HttpError

MAX_XML_BYTES = 50 * 1024 * 1024


def _validate_url(value, status):
    if not isinstance(value, str) or not value.strip():
        raise HttpError(status, "Expected a nonempty HTTP or HTTPS URL.")
    value = value.strip()
    try:
        parts = urlsplit(value)
        valid = (
            parts.scheme in ("http", "https")
            and bool(parts.hostname)
            and not any(ch.isspace() or ord(ch) < 32 for ch in value)
        )
        if parts.port == 0:
            valid = False
    except ValueError:
        valid = False
    if not valid:
        raise HttpError(status, "Expected a valid HTTP or HTTPS URL.")
    return value


def _download_xml(url):
    try:
        with requests.get(url, timeout=(5, 30), stream=True) as result:
            result.raise_for_status()
            base_url = result.url
            data = bytearray()
            for chunk in result.iter_content(chunk_size=65536):
                data.extend(chunk)
                if len(data) > MAX_XML_BYTES:
                    raise HttpError(502, "Sitemap exceeds the size limit.")
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap.") from None

    if data.startswith(b"\x1f\x8b"):
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as compressed:
                data = compressed.read(MAX_XML_BYTES + 1)
        except (OSError, EOFError, zlib.error):
            raise HttpError(502, "Invalid gzip sitemap.") from None
        if len(data) > MAX_XML_BYTES:
            raise HttpError(502, "Sitemap exceeds the size limit.")

    parser = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)
    try:
        root = etree.fromstring(bytes(data), parser=parser)
    except etree.XMLSyntaxError:
        raise HttpError(502, "Sitemap is not valid XML.") from None
    if root.getroottree().docinfo.doctype:
        raise HttpError(502, "Sitemaps must not contain a document type declaration.")
    return root, base_url


def _locations(root, entry_name):
    namespace = etree.QName(root).namespace
    prefix = f"{{{namespace}}}" if namespace else ""
    for entry in root.iterchildren(tag=prefix + entry_name):
        for loc in entry.iterchildren(tag=prefix + "loc"):
            if loc.text and (address := loc.text.strip()):
                yield address


def handle(args, request, response):
    url = _validate_url(args.get("url"), 400)
    root, base_url = _download_xml(url)
    root_name = etree.QName(root).localname

    if root_name == "urlset":
        return list(_locations(root, "url"))
    if root_name != "sitemapindex":
        raise HttpError(502, "Expected a sitemapindex or urlset root element.")

    addresses = []
    for location in _locations(root, "sitemap"):
        try:
            sitemap_url = urljoin(base_url, location)
        except ValueError:
            raise HttpError(502, "Invalid sitemap location.") from None
        sitemap, _ = _download_xml(_validate_url(sitemap_url, 502))
        if etree.QName(sitemap).localname != "urlset":
            raise HttpError(502, "A referenced sitemap must have a urlset root element.")
        addresses.extend(_locations(sitemap, "url"))
    return addresses
