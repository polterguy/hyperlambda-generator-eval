import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    page = requests.get("https://quotes.toscrape.com/", timeout=20)
    page.raise_for_status()
    soup = BeautifulSoup(page.text, "html.parser")
    return [author.get_text(strip=True) for author in soup.select("small.author")]
