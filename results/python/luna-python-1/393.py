import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = "https://crawler-test.com/links/nofollow_and_follow"

    try:
        page = requests.get(url, timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not download the page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    links = soup.find_all("a")
    nofollow = sum(
        1
        for link in links
        if "nofollow" in (link.get("rel") or [])
    )

    return {
        "nofollow": nofollow,
        "followed": len(links) - nofollow,
    }
