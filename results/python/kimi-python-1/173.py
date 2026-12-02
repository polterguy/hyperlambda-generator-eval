import csv
import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    src = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    dst = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/big-sales.json")

    rows = []
    try:
        with open(src, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    amount = float(row["amount"])
                except (TypeError, ValueError):
                    continue
                if amount >= 100:
                    rows.append({
                        "id": row["id"],
                        "amount": row["amount"],
                        "category": row["category"],
                    })
    except FileNotFoundError:
        raise HttpError(400, "sales.csv not found")

    with open(dst, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)

    log("info", "filtered sales rows", count=len(rows))
    return {"count": len(rows)}
