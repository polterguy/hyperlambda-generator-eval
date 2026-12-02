import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://www.scrapethissite.com/pages/simple/"


def handle(args, request, response):
    try:
        res = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        res.raise_for_status()
    except requests.RequestException as e:
        log("error", "Failed to fetch page", url=URL, error=str(e))
        raise HttpError(502, f"Failed to fetch the page: {e}")

    soup = BeautifulSoup(res.text, "lxml")
    names = [h3.get_text(strip=True) for h3 in soup.find_all("h3", class_="country-name")]

    log("info", "Extracted country names", count=len(names))
    return names
