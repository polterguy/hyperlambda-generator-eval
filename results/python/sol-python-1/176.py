from pathlib import Path

import requests
import yaml
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get(
            "https://www.scrapethissite.com/pages/simple/",
            timeout=30,
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the countries page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    countries = [
        heading.get_text().strip()
        for heading in soup.select("h3.country-name")
    ]

    output = Path(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/countries.yaml")
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(yaml.safe_dump(countries, allow_unicode=True), encoding="utf-8")

    return {"count": len(countries)}
