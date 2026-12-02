import requests
from bs4 import BeautifulSoup

from runtime import HttpError

URL = "https://books.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=20)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    h3 = soup.find("h3")
    if h3 is None:
        raise HttpError(502, "No h3 element found on the page")

    anchor = h3.find("a")
    if anchor is None or not anchor.has_attr("title"):
        raise HttpError(502, "The first h3 contains no anchor with a title attribute")

    price_p = h3.find_next("p", class_="price_color")
    if price_p is None:
        raise HttpError(502, "No following p element with class price_color found")

    return {
        "title": anchor["title"],
        "price": price_p.get_text(strip=True),
    }
