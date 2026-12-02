import xml.etree.ElementTree as ET

import requests

from runtime import HttpError, log

USER_AGENT = "sitemap-counter/1.0"


def _local_name(tag):
    """Return the local part of an XML tag, ignoring any namespace."""
    if not isinstance(tag, str):
        return ""
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def handle(args, request, response):
    url = args.get("url")
    if url is None:
        raise HttpError(400, "Missing mandatory argument: url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Argument 'url' must be a non-empty string")

    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        raise HttpError(400, "Argument 'url' must be an http(s) URL")

    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": USER_AGENT, "Accept": "application/xml, text/xml, */*"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(400, f"Could not download sitemap from 'url': {exc}")

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as exc:
        raise HttpError(400, f"The document at 'url' is not valid XML: {exc}")

    pages = 0
    secure = 0
    for elem in root.iter():
        if _local_name(elem.tag) != "url":
            continue
        pages += 1
        for child in elem:
            if _local_name(child.tag) == "loc":
                if (child.text or "").strip().lower().startswith("https://"):
                    secure += 1
                break

    log("info", "Sitemap parsed", url=url, pages=pages, secure=secure)

    return {"pages": pages, "secure": secure}
