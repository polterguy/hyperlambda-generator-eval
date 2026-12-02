import re
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)


def handle(args, request, response):
    url = args.get("url")
    if url is None:
        raise HttpError(400, "Missing mandatory argument: url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Argument 'url' must be a non-empty string")

    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "Argument 'url' must be a valid http(s) URL")

    try:
        page = requests.get(
            url,
            timeout=20,
            headers={"User-Agent": _USER_AGENT, "Accept": "text/html,*/*"},
        )
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download the page at 'url': {exc}")

    soup = BeautifulSoup(page.content, "lxml")
    meta = soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)})
    if meta is None or not meta.has_attr("content"):
        raise HttpError(404, "No meta element with name 'description' found at 'url'")

    return meta["content"]
