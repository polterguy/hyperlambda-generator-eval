import csv
import json
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir"

    with open(path(f"{directory}/sales.csv"), encoding="utf-8-sig", newline="") as source:
        rows = [
            row for row in csv.DictReader(source)
            if Decimal(row["amount"]) >= 100
        ]

    with open(path(f"{directory}/big-sales.json"), "w", encoding="utf-8") as destination:
        json.dump(rows, destination, ensure_ascii=False)

    return {"count": len(rows)}
