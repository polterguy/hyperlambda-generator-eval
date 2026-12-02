from runtime import HttpError, path, virtual, db_path, log
import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "mandatory argument 'url' is missing or invalid")

    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; canonical-fetcher/1.0)"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"failed to download page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    link = soup.find("link", rel="canonical")

    if link is None:
        return "none"

    href = link.get("href")
    if not href:
        return "none"

    return href
