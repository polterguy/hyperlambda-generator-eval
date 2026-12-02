import csv

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the quotes page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    records = []
    for quote in soup.select("div.quote"):
        author = quote.select_one("small.author")
        text = quote.select_one("span.text")
        if author is None or text is None:
            raise HttpError(502, "The quotes page contains an incomplete quote.")
        records.append({"author": author.get_text(), "text": text.get_text()})

    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.csv")
    with open(destination, "w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=["author", "text"])
        writer.writeheader()
        writer.writerows(records)

    return {"count": len(records)}
