import csv
import json
import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    target = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/big-sales.json")

    if not os.path.isfile(source):
        raise HttpError(400, "sales.csv not found")

    rows = []
    with open(source, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw = (row.get("amount") or "").strip()
            try:
                amount = float(raw)
            except (ValueError, TypeError):
                continue
            if amount >= 100:
                rows.append({
                    "id": row.get("id"),
                    "amount": int(amount) if amount.is_integer() else amount,
                    "category": row.get("category"),
                })

    with open(target, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)

    log("info", "wrote filtered sales rows", count=len(rows), target=virtual(target))
    return {"count": len(rows)}
