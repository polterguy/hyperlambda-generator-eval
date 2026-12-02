import gzip
import io
from urllib.parse import urljoin, urlsplit

import requests
from lxml import etree

from runtime import HttpError


_MAX_XML_BYTES = 50 * 1024 * 1024


def _is_http_url(value):
    try:
        parts = urlsplit(value)
        return (
            parts.scheme in ("http", "https")
            and bool(parts.hostname)
            and parts.username is None
            and parts.password is None
            and (parts.port is None or parts.port > 0)
        )
    except ValueError:
        return False


def _download_xml(url):
    try:
        with requests.get(url, timeout=(5, 30), stream=True) as download:
            download.raise_for_status()
            document = bytearray()
            for chunk in download.iter_content(chunk_size=65536):
                document.extend(chunk)
                if len(document) > _MAX_XML_BYTES:
                    raise HttpError(502, "The sitemap exceeds the size limit.")
            final_url = download.url
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap.") from None

    if document.startswith(b"\x1f\x8b"):
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(document)) as compressed:
                document = compressed.read(_MAX_XML_BYTES + 1)
        except (OSError, EOFError):
            raise HttpError(502, "The sitemap has invalid gzip data.") from None
        if len(document) > _MAX_XML_BYTES:
            raise HttpError(502, "The sitemap exceeds the size limit.")

    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        root = etree.fromstring(bytes(document), parser=parser)
    except etree.XMLSyntaxError:
        raise HttpError(502, "The sitemap is not valid XML.") from None
    return root, final_url


def _locations(root, entry_name):
    namespace = etree.QName(root).namespace
    prefix = f"{{{namespace}}}" if namespace else ""
    for entry in root.iterchildren(prefix + entry_name):
        for loc in entry.iterchildren(prefix + "loc"):
            value = (loc.text or "").strip()
            if value:
                yield value


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not _is_http_url(url.strip()):
        raise HttpError(400, "The url argument must be an absolute HTTP or HTTPS URL.")

    root, final_url = _download_xml(url.strip())
    kind = etree.QName(root).localname
    if kind == "urlset":
        return list(_locations(root, "url"))
    if kind != "sitemapindex":
        raise HttpError(502, "The XML root must be sitemapindex or urlset.")

    addresses = []
    for location in _locations(root, "sitemap"):
        try:
            child_url = urljoin(final_url, location)
        except ValueError:
            raise HttpError(502, "The sitemap index contains an invalid URL.") from None
        if not _is_http_url(child_url):
            raise HttpError(502, "The sitemap index contains an invalid URL.")
        child, _ = _download_xml(child_url)
        if etree.QName(child).localname != "urlset":
            raise HttpError(502, "A referenced sitemap does not have a urlset root.")
        addresses.extend(_locations(child, "url"))
    return addresses
