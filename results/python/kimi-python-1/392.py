import requests
from bs4 import BeautifulSoup

URL = "https://crawler-test.com/links/page_with_external_links"


def handle(args, request, response):
    html = requests.get(URL, timeout=30).text
    soup = BeautifulSoup(html, "lxml")

    seen = set()
    result = []
    for tag in soup.find_all("a", href=True):
        href = tag["href"]
        if not href.startswith(("http://", "https://")):
            continue
        if href.startswith("https://crawler-test.com"):
            continue
        if href in seen:
            continue
        seen.add(href)
        result.append(href)

    return result
