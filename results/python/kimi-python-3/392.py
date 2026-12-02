import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://crawler-test.com/links/page_with_external_links"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to download page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    seen = set()
    result = []
    for tag in soup.find_all("a", href=True):
        href = tag["href"]
        if not (href.startswith("http://") or href.startswith("https://")):
            continue
        if href.startswith("https://crawler-test.com"):
            continue
        if href in seen:
            continue
        seen.add(href)
        result.append(href)

    return result
