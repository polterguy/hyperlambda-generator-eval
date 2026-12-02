import csv
import json

from runtime import path


def handle(args, request, response):
    input_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"
    )
    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/big-sales.json"
    )

    rows = []
    with open(input_path, "r", newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            try:
                if float(row["amount"]) >= 100:
                    rows.append(row)
            except (KeyError, TypeError, ValueError):
                continue

    with open(output_path, "w", encoding="utf-8") as json_file:
        json.dump(rows, json_file, ensure_ascii=False, indent=2)

    return {"count": len(rows)}
