import requests
from bs4 import BeautifulSoup

URL = "https://www.scrapethissite.com/pages/simple/"


def handle(args, request, response):
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")
    return [h3.get_text().strip() for h3 in soup.find_all("h3", class_="country-name")]
