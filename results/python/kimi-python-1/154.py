import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/simple/"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")
    return [h3.get_text().strip() for h3 in soup.find_all("h3", class_="country-name")]
