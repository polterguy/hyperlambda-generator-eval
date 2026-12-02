import csv
import json
from runtime import HttpError, path


def _to_number(value):
    f = float(value)
    return int(f) if f.is_integer() else f


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    json_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/big-sales.json")

    rows = []
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    amount = float(row["amount"])
                except (TypeError, ValueError):
                    continue
                if amount >= 100:
                    rows.append({
                        "id": row["id"],
                        "amount": _to_number(row["amount"]),
                        "category": row["category"],
                    })
    except FileNotFoundError:
        raise HttpError(400, "sales.csv not found")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)

    return {"count": len(rows)}
