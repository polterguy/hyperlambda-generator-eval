from pathlib import Path

import requests
import yaml
from bs4 import BeautifulSoup
from runtime import HttpError, path

URL = "https://www.scrapethissite.com/pages/simple/"
OUTPUT = "/modules/fine-tune-hyperlambda/generator-eval/workdir/countries.yaml"


def handle(args, request, response):
    try:
        page = requests.get(URL, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the country list.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    names = [heading.get_text().strip() for heading in soup.select("h3.country-name")]

    destination = Path(path(OUTPUT))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(yaml.safe_dump(names, allow_unicode=True), encoding="utf-8")
    return {"count": len(names)}
