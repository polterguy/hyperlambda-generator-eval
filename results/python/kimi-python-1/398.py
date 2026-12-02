import xml.etree.ElementTree as ET

import requests

from runtime import HttpError, path, virtual, db_path, log

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Invalid arguments")

    path_arg = args.get("path")
    if path_arg is None:
        raise HttpError(400, "Missing mandatory argument 'path'")
    if not isinstance(path_arg, str):
        raise HttpError(400, "Argument 'path' must be a string")

    try:
        resp = requests.get(SITEMAP_URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to download sitemap", error=str(exc))
        raise HttpError(502, "Failed to download the sitemap")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        log("error", "Failed to parse sitemap XML", error=str(exc))
        raise HttpError(502, "Failed to parse the sitemap XML")

    locs = []
    for element in root.iter():
        # Match any tag whose local name is "loc", regardless of namespace
        tag = element.tag
        if isinstance(tag, str) and tag.rsplit("}", 1)[-1] == "loc":
            text = element.text or ""
            if path_arg in text:
                locs.append(text)

    return locs
