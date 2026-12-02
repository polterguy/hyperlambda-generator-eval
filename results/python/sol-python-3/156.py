import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=10)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the Books to Scrape homepage.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    heading = soup.find("h3")
    if heading is None:
        raise HttpError(502, "No book heading was found.")

    anchor = heading.find("a")
    price = heading.find_next("p", class_="price_color")
    if anchor is None or not anchor.has_attr("title") or price is None:
        raise HttpError(502, "The first book's title or price was not found.")

    return {"title": anchor["title"], "price": price.get_text(strip=True)}
