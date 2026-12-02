import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = "https://crawler-test.com/links/page_with_external_links"
    try:
        page = requests.get(url, timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download the HTML page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    addresses = []
    seen = set()
    for link in soup.find_all("a", href=True):
        href = link["href"]
        if (
            href.startswith(("http://", "https://"))
            and not href.startswith("https://crawler-test.com")
            and href not in seen
        ):
            seen.add(href)
            addresses.append(href)
    return addresses
