import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = "https://crawler-test.com/links/page_with_external_links"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Unable to download page: {exc}") from exc

    soup = BeautifulSoup(page.text, "html.parser")
    results = []
    seen = set()

    for link in soup.find_all("a", href=True):
        href = link["href"]
        if (
            (href.startswith("http://") or href.startswith("https://"))
            and not href.startswith("https://crawler-test.com")
            and href not in seen
        ):
            seen.add(href)
            results.append(href)

    return results
