import os

import requests
import yaml
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://www.scrapethissite.com/pages/simple/"
OUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/countries.yaml"


def handle(args, request, response):
    try:
        resp = requests.get(
            URL,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; country-scraper/1.0)"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    countries = [
        h3.get_text(strip=True)
        for h3 in soup.find_all("h3", class_="country-name")
    ]

    yaml_text = yaml.safe_dump(countries, allow_unicode=True, sort_keys=False)

    real_path = path(OUT_FILE)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", encoding="utf-8") as fh:
        fh.write(yaml_text)

    log("info", "Wrote country names to YAML", count=len(countries), file=virtual(real_path))

    return {"count": len(countries)}
