import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = "https://crawler-test.com/links/page_with_external_links"
    try:
        page = requests.get(url, timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download the HTML page.") from exc

    document = BeautifulSoup(page.content, "html.parser")
    return list(dict.fromkeys(
        href
        for link in document.find_all("a", href=True)
        if (href := link["href"]).startswith(("http://", "https://"))
        and not href.startswith("https://crawler-test.com")
    ))
