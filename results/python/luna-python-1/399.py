import requests
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url is required.")

    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise HttpError(400, "A valid HTTP or HTTPS url is required.")

    try:
        result = requests.get(url, timeout=(5, 30))
        result.raise_for_status()
        root = ET.fromstring(result.content)
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap index.")
    except ET.ParseError:
        raise HttpError(502, "The sitemap index contains invalid XML.")

    def local_name(tag):
        return tag.rsplit("}", 1)[-1]

    if local_name(root.tag) != "sitemapindex":
        raise HttpError(502, "The URL did not return a sitemap index.")

    locations = []
    for sitemap in root:
        if local_name(sitemap.tag) != "sitemap":
            continue
        for child in sitemap:
            if local_name(child.tag) == "loc" and child.text:
                locations.append(child.text.strip())
                break

    return locations
