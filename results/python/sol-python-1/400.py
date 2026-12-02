import gzip
import io
from urllib.parse import urljoin, urlsplit

import requests
from lxml import etree
from runtime import HttpError

SITEMAP_NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"
MAX_XML_BYTES = 50 * 1024 * 1024


def http_url(value, status):
    if not isinstance(value, str) or not value.strip():
        raise HttpError(status, "Expected an HTTP or HTTPS URL.")
    value = value.strip()
    if any(char.isspace() or ord(char) < 32 for char in value):
        raise HttpError(status, "Invalid URL.")
    try:
        parsed = urlsplit(value)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError
        if parsed.port == 0:
            raise ValueError
        requests.Request("GET", value).prepare()
    except (ValueError, requests.exceptions.RequestException) as exc:
        raise HttpError(status, "Invalid HTTP or HTTPS URL.") from exc
    return value


def download_xml(session, url, expected_root):
    try:
        with session.get(url, timeout=(5, 30), stream=True) as result:
            result.raise_for_status()
            base_url = result.url
            data = bytearray()
            for chunk in result.iter_content(chunk_size=65536):
                data.extend(chunk)
                if len(data) > MAX_XML_BYTES:
                    raise HttpError(502, "Sitemap exceeds the size limit.")

        if data.startswith(b"\x1f\x8b"):
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as compressed:
                data = compressed.read(MAX_XML_BYTES + 1)
            if len(data) > MAX_XML_BYTES:
                raise HttpError(502, "Sitemap exceeds the size limit.")

        parser = etree.XMLParser(
            resolve_entities=False, load_dtd=False, no_network=True
        )
        root = etree.fromstring(bytes(data), parser=parser)
    except (requests.exceptions.RequestException, OSError, EOFError,
            etree.XMLSyntaxError) as exc:
        raise HttpError(502, "Could not download or parse a sitemap.") from exc

    if root.tag == expected_root:
        prefix = ""
    elif root.tag == f"{{{SITEMAP_NAMESPACE}}}{expected_root}":
        prefix = f"{{{SITEMAP_NAMESPACE}}}"
    else:
        raise HttpError(502, f"Expected a {expected_root} XML document.")
    return root, prefix, base_url


def locations(root, prefix, entry_name):
    for entry in root.iterfind(prefix + entry_name):
        for loc in entry.iterfind(prefix + "loc"):
            value = (loc.text or "").strip()
            if value:
                yield value


def handle(args, request, response):
    url = http_url(args.get("url"), 400)
    pages = []
    with requests.Session() as session:
        index, prefix, base_url = download_xml(session, url, "sitemapindex")
        for location in locations(index, prefix, "sitemap"):
            try:
                sitemap_url = urljoin(base_url, location)
            except ValueError as exc:
                raise HttpError(502, "Invalid sitemap location.") from exc
            sitemap_url = http_url(sitemap_url, 502)
            sitemap, sitemap_prefix, _ = download_xml(session, sitemap_url, "urlset")
            pages.extend(locations(sitemap, sitemap_prefix, "url"))
    return pages
