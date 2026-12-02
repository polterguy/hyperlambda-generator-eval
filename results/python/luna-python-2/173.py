import csv
import json

from runtime import path


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/big-sales.json")

    with open(source, newline="", encoding="utf-8") as csv_file:
        rows = [
            row
            for row in csv.DictReader(csv_file)
            if float(row["amount"]) >= 100
        ]

    with open(destination, "w", encoding="utf-8") as json_file:
        json.dump(rows, json_file, ensure_ascii=False, indent=2)

    return {"count": len(rows)}
