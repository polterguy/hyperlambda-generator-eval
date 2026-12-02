from runtime import HttpError

import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: url")

    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        raise HttpError(400, "Invalid url: must be an absolute http(s) URL")

    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; title-fetcher/1.0)"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    title = soup.find("title")
    if title is None:
        return ""
    return title.get_text().strip()
