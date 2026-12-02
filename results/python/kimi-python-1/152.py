import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    resp = requests.get("https://quotes.toscrape.com/", timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    return [small.get_text(strip=True) for small in soup.find_all("small", class_="author")]
