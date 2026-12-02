import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get(
            "https://books.toscrape.com/catalogue/page-2.html",
            timeout=10,
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the book catalogue page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    return {"count": len(soup.find_all("article"))}
