import csv
import json
from decimal import Decimal, InvalidOperation

from runtime import HttpError, path


def handle(args, request, response):
    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    rows = []

    with open(path(f"{directory}/sales.csv"), encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        for row in reader:
            try:
                amount = Decimal(row["amount"])
            except (InvalidOperation, TypeError):
                raise HttpError(422, f"Invalid amount on CSV line {reader.line_num}.") from None
            if not amount.is_finite():
                raise HttpError(422, f"Invalid amount on CSV line {reader.line_num}.")
            if amount >= 100:
                rows.append(row)

    with open(path(f"{directory}/big-sales.json"), "w", encoding="utf-8") as destination:
        json.dump(rows, destination, ensure_ascii=False)

    return {"count": len(rows)}
