from runtime import HttpError

import requests
from bs4 import BeautifulSoup

URL = "https://www.scrapethissite.com/pages/simple/"


def handle(args, request, response):
    try:
        res = requests.get(
            URL,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; counter/1.0)"},
        )
        res.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(res.text, "lxml")
    headings = soup.find_all("h3", class_="country-name")

    return {"count": len(headings)}
