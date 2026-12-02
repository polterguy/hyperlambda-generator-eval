import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://books.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}")

    soup = BeautifulSoup(resp.text, "lxml")

    h3 = soup.find("h3")
    if h3 is None:
        raise HttpError(502, "No h3 element found on the page")

    anchor = h3.find("a")
    if anchor is None or not anchor.has_attr("title"):
        raise HttpError(502, "No anchor with a title attribute found inside the first h3")

    price_p = h3.find_next("p", class_="price_color")
    if price_p is None:
        raise HttpError(502, "No following p.price_color element found")

    return {
        "title": anchor["title"],
        "price": price_p.get_text(strip=True),
    }
