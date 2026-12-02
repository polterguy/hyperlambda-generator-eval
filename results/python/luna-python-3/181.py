import csv
import os
from collections import Counter

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch quotes page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    counts = Counter(
        element.get_text(strip=True)
        for element in soup.select("div.quote small.author")
    )

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/author-counts.csv"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["author", "count"])
        writer.writerows(counts.items())

    return {"count": len(counts)}
