import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, 'missing or invalid mandatory argument "url"')

    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; canonical-fetcher/1.0)"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"failed to download page: {exc}")

    soup = BeautifulSoup(resp.text, "html.parser")
    link = soup.find("link", rel="canonical")
    if link is None or not link.get("href"):
        return "none"
    return link["href"]
