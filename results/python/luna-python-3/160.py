import csv
from decimal import Decimal

from runtime import HttpError, path


def handle(args, request, response):
    total = Decimal("0")
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"),
                  newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                total += Decimal(row["amount"])
    except (OSError, KeyError, ValueError) as exc:
        raise HttpError(400, f"Unable to read sales amounts: {exc}")

    value = int(total) if total == total.to_integral_value() else float(total)
    return {"total": value}
