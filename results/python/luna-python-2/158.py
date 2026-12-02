import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = "https://books.toscrape.com/catalogue/page-2.html"
    try:
        page = requests.get(url, timeout=15)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Could not fetch the books page")

    soup = BeautifulSoup(page.text, "html.parser")
    return {"count": len(soup.find_all("article"))}
