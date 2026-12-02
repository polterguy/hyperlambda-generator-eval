import requests
from bs4 import BeautifulSoup
from runtime import HttpError

URL = "https://crawler-test.com/links/page_with_external_links"


def handle(args, request, response):
    try:
        page = requests.get(URL, timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download the requested page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    addresses = {}
    for link in soup.find_all("a", href=True):
        href = link["href"]
        if href.startswith(("http://", "https://")) and not href.startswith(
            "https://crawler-test.com"
        ):
            addresses[href] = None

    return list(addresses)
