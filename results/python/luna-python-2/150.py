import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    page = requests.get("https://books.toscrape.com/", timeout=20)
    page.raise_for_status()
    soup = BeautifulSoup(page.text, "html.parser")
    return {"count": len(soup.find_all("article"))}
