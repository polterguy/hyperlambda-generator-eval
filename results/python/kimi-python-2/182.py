import csv

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://www.scrapethissite.com/pages/forms/"
OUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.csv"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", error=str(exc))
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    records = []
    for row in soup.select("tr.team"):
        name_td = row.select_one("td.name")
        year_td = row.select_one("td.year")
        wins_td = row.select_one("td.wins")
        losses_td = row.select_one("td.losses")
        if not (name_td and year_td and wins_td and losses_td):
            continue
        records.append({
            "name": name_td.get_text().strip(),
            "year": year_td.get_text().strip(),
            "wins": wins_td.get_text().strip(),
            "losses": losses_td.get_text().strip(),
        })

    real_path = path(OUT_FILE)
    with open(real_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "year", "wins", "losses"])
        writer.writeheader()
        writer.writerows(records)

    log("info", "wrote hockey csv", count=len(records), file=OUT_FILE)
    return {"count": len(records)}
