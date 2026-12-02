import csv
import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://quotes.toscrape.com/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch quotes page", error=str(exc))
        raise HttpError(502, "Failed to fetch quotes page")

    soup = BeautifulSoup(page.text, "html.parser")
    records = []
    for quote in soup.select("div.quote"):
        text = quote.select_one("span.text")
        author = quote.select_one("small.author")
        if text is not None and author is not None:
            records.append({
                "author": author.get_text(strip=True),
                "text": text.get_text(strip=True),
            })

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.csv"
    )
    try:
        with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=["author", "text"])
            writer.writeheader()
            writer.writerows(records)
    except OSError as exc:
        log("error", "Failed to write quotes CSV", error=str(exc))
        raise HttpError(500, "Failed to write quotes CSV")

    return {"count": len(records)}
