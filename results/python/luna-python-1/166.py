import csv
from decimal import Decimal

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    total = Decimal(0)
    count = 0

    try:
        with open(file_path, newline="", encoding="utf-8") as csv_file:
            for row in csv.DictReader(csv_file):
                total += Decimal(row["amount"])
                count += 1
    except (OSError, KeyError, ValueError, ArithmeticError) as exc:
        raise HttpError(400, f"Unable to read sales data: {exc}")

    if count == 0:
        raise HttpError(400, "The sales CSV contains no data rows.")

    return {"avg_amount": int(total / count)}
