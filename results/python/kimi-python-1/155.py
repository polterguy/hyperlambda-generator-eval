import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://www.scrapethissite.com/pages/simple/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch the page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    countries = soup.find_all("h3", class_="country-name")

    log("info", "counted countries", count=len(countries))
    return {"count": len(countries)}
