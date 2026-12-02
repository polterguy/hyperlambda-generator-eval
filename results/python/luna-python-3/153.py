import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    page = requests.get("https://quotes.toscrape.com/", timeout=15)
    page.raise_for_status()
    soup = BeautifulSoup(page.text, "html.parser")
    return {"count": len(soup.select("div.quote"))}
