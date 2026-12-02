import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get(
            "https://books.toscrape.com/catalogue/page-2.html",
            timeout=20,
        )
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to fetch the books page")

    soup = BeautifulSoup(page.text, "html.parser")
    return {"count": len(soup.select("article"))}
