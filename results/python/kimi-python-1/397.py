from runtime import HttpError

import requests
import xml.etree.ElementTree as ET


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: url")

    try:
        resp = requests.get(url.strip(), timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, f"Failed to download sitemap: {exc}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(400, f"Could not parse XML sitemap: {exc}")

    locs = []
    for elem in root.iter():
        tag = elem.tag
        if not isinstance(tag, str):
            continue
        # Strip any namespace (expanded as "{uri}local") or raw prefix ("ns:local")
        local = tag.rsplit("}", 1)[-1].rsplit(":", 1)[-1]
        if local == "loc":
            locs.append(elem.text if elem.text is not None else "")

    return locs
