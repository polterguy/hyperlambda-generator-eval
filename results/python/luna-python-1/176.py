import os

import requests
import yaml
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/simple/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch the country list: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    countries = [
        element.get_text().strip()
        for element in soup.select("h3.country-name")
    ]

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/countries.yaml"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as output:
        yaml.safe_dump(countries, output, allow_unicode=True, sort_keys=False)

    return {"count": len(countries)}
