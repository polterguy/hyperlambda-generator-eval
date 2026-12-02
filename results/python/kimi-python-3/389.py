import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: url")

    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; title-fetcher)"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download the page at url: {exc}")

    soup = BeautifulSoup(resp.text, "html.parser")
    title = soup.find("title")
    if title is None:
        return None
    return title.get_text()
