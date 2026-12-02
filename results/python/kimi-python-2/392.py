import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    url = "https://crawler-test.com/links/page_with_external_links"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")

    seen = set()
    result = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if not (href.startswith("http://") or href.startswith("https://")):
            continue
        if href.startswith("https://crawler-test.com"):
            continue
        if href in seen:
            continue
        seen.add(href)
        result.append(href)

    return result
