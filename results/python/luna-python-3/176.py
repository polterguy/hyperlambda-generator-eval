import os

import requests
import yaml
from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    page = requests.get("https://www.scrapethissite.com/pages/simple/", timeout=30)
    page.raise_for_status()

    soup = BeautifulSoup(page.text, "html.parser")
    names = [
        element.get_text().strip()
        for element in soup.select("h3.country-name")
    ]

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/countries.yaml"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as output:
        yaml.safe_dump(names, output, allow_unicode=True, sort_keys=False)

    return {"count": len(names)}
