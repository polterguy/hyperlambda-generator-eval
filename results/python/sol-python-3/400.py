import gzip
import io
from urllib.parse import urljoin, urlsplit
import zlib

from lxml import etree
import requests

from runtime import HttpError


_MAX_SITEMAP_BYTES = 50 * 1024 * 1024


def _validate_url(value, status):
    if not isinstance(value, str) or not value.strip():
        raise HttpError(status, "Expected an HTTP or HTTPS URL.")
    value = value.strip()
    try:
        parts = urlsplit(value)
        valid = parts.scheme in ("http", "https") and bool(parts.hostname)
        _ = parts.port
    except ValueError:
        valid = False
    if not valid:
        raise HttpError(status, "Expected an HTTP or HTTPS URL.")
    return value


def _download_xml(session, url, expected_root, invalid_url_status):
    url = _validate_url(url, invalid_url_status)
    try:
        with session.get(url, stream=True, timeout=(5, 30)) as result:
            result.raise_for_status()
            data = bytearray()
            for chunk in result.iter_content(chunk_size=65536):
                if len(data) + len(chunk) > _MAX_SITEMAP_BYTES:
                    raise HttpError(502, "Sitemap exceeds the size limit.")
                data.extend(chunk)
            final_url = result.url
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(invalid_url_status, "Invalid sitemap URL.") from None
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap.") from None

    try:
        if data.startswith(b"\x1f\x8b"):
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as compressed:
                data = compressed.read(_MAX_SITEMAP_BYTES + 1)
            if len(data) > _MAX_SITEMAP_BYTES:
                raise HttpError(502, "Sitemap exceeds the size limit.")

        parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
        root = etree.fromstring(data, parser=parser)
    except (OSError, EOFError, zlib.error, etree.XMLSyntaxError):
        raise HttpError(502, "The sitemap is not valid XML.") from None

    name = etree.QName(root)
    if name.localname != expected_root:
        raise HttpError(502, f"Expected a sitemap with a {expected_root} root.")
    prefix = f"{{{name.namespace}}}" if name.namespace else ""
    return root, prefix, final_url


def _locations(root, prefix, entry_name):
    for entry in root.iterchildren(tag=prefix + entry_name):
        for loc in entry.iterchildren(tag=prefix + "loc"):
            if loc.text and loc.text.strip():
                yield loc.text.strip()


def handle(args, request, response):
    pages = []
    with requests.Session() as session:
        index, prefix, index_url = _download_xml(
            session, args.get("url"), "sitemapindex", 400
        )
        for location in _locations(index, prefix, "sitemap"):
            try:
                sitemap_url = urljoin(index_url, location)
            except ValueError:
                raise HttpError(502, "The index contains an invalid sitemap URL.") from None
            sitemap, sitemap_prefix, _ = _download_xml(
                session, sitemap_url, "urlset", 502
            )
            pages.extend(_locations(sitemap, sitemap_prefix, "url"))
    return pages
