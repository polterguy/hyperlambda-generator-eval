from urllib.parse import urlsplit

import requests
from lxml import etree
from runtime import HttpError

SITEMAP_NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"
MAX_SITEMAP_BYTES = 50 * 1024 * 1024


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url or any(
        char.isspace() or ord(char) < 32 or ord(char) == 127 for char in url
    ):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL")

    try:
        parsed = urlsplit(url)
        port = parsed.port
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or port == 0
        ):
            raise ValueError
    except ValueError:
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL") from None

    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    try:
        with requests.get(url, stream=True, timeout=(5, 15)) as sitemap:
            sitemap.raise_for_status()
            size = 0
            for chunk in sitemap.iter_content(chunk_size=64 * 1024):
                size += len(chunk)
                if size > MAX_SITEMAP_BYTES:
                    raise HttpError(502, "The sitemap exceeds the 50 MiB size limit")
                parser.feed(chunk)
        root = parser.close()
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL") from None
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap") from None
    except etree.XMLSyntaxError:
        raise HttpError(502, "The downloaded sitemap is not valid XML") from None

    if root.getroottree().docinfo.doctype:
        raise HttpError(502, "Sitemap XML must not contain a DOCTYPE")

    if root.tag == f"{{{SITEMAP_NAMESPACE}}}urlset":
        prefix = f"{{{SITEMAP_NAMESPACE}}}"
    elif root.tag == "urlset":
        prefix = ""
    else:
        raise HttpError(502, "The downloaded sitemap does not have a urlset root")

    return [
        "".join(loc.itertext())
        for entry in root.iterchildren(f"{prefix}url")
        for loc in entry.iterchildren(f"{prefix}loc")
    ]
