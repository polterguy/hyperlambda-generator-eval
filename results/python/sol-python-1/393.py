import requests
from bs4 import BeautifulSoup

from runtime import HttpError

URL = "https://crawler-test.com/links/nofollow_and_follow_link"


def handle(args, request, response):
    try:
        page = requests.get(URL, timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download the HTML page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    counts = {"nofollow": 0, "followed": 0}
    for link in soup.find_all("a", href=True):
        rel = link.get_attribute_list("rel")
        key = "nofollow" if any(token.lower() == "nofollow" for token in rel) else "followed"
        counts[key] += 1
    return counts
