import requests
from bs4 import BeautifulSoup

URL = "https://books.toscrape.com/"


def handle(args, request, response):
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")
    titles = [a["title"] for a in soup.select("h3 a") if a.has_attr("title")]
    return titles
