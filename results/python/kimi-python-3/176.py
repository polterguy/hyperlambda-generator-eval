import requests
from bs4 import BeautifulSoup
import yaml

from runtime import HttpError, path, virtual, db_path, log


URL = "https://www.scrapethissite.com/pages/simple/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/countries.yaml"


def handle(args, request, response):
    try:
        http_response = requests.get(URL, timeout=30)
        http_response.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(http_response.text, "lxml")
    countries = [
        element.get_text().strip()
        for element in soup.find_all("h3", class_="country-name")
    ]

    yaml_text = yaml.safe_dump(countries, allow_unicode=True, default_flow_style=False)

    real_path = path(OUTPUT_FILE)
    with open(real_path, "w", encoding="utf-8") as file:
        file.write(yaml_text)

    log("info", "Wrote country names to YAML", count=len(countries), file=OUTPUT_FILE)

    return {"count": len(countries)}
