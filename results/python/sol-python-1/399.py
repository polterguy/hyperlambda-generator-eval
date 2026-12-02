from urllib.parse import urlsplit

import requests
from lxml import etree

from runtime import HttpError


SITEMAP_NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"
MAX_XML_BYTES = 50 * 1024 * 1024


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a non-empty string.")

    url = url.strip()
    try:
        parsed = urlsplit(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError
        _ = parsed.port
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None

    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        with requests.get(url, stream=True, timeout=(5, 15)) as download:
            download.raise_for_status()
            size = 0
            for chunk in download.iter_content(chunk_size=65536):
                size += len(chunk)
                if size > MAX_XML_BYTES:
                    raise HttpError(422, "The sitemap index exceeds 50 MiB.")
                parser.feed(chunk)
            root = parser.close()
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not download the sitemap index.") from None
    except etree.XMLSyntaxError:
        raise HttpError(422, "The downloaded document is not valid XML.") from None

    if root.getroottree().docinfo.doctype:
        raise HttpError(422, "The sitemap index must not contain a DOCTYPE.")

    if root.tag == f"{{{SITEMAP_NAMESPACE}}}sitemapindex":
        prefix = f"{{{SITEMAP_NAMESPACE}}}"
    elif root.tag == "sitemapindex":
        prefix = ""
    else:
        raise HttpError(422, "The downloaded XML is not a sitemap index.")

    return [
        (loc.text or "").strip()
        for sitemap in root.iterchildren(f"{prefix}sitemap")
        for loc in sitemap.iterchildren(f"{prefix}loc")
    ]
