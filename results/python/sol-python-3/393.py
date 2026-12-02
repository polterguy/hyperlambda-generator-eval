import requests
from bs4 import BeautifulSoup
from runtime import HttpError

URL = "https://crawler-test.com/links/nofollow_and_follow_link"


def handle(args, request, response):
    try:
        page = requests.get(URL, timeout=15)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Could not download the target page.") from None

    document = BeautifulSoup(page.content, "html.parser")
    counts = {"nofollow": 0, "followed": 0}
    for link in document.find_all("a", href=True):
        is_nofollow = any(
            token.lower() == "nofollow" for token in link.get("rel", [])
        )
        counts["nofollow" if is_nofollow else "followed"] += 1

    return counts
