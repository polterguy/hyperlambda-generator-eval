import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    total = Decimal(0)
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as sales_file:
        for row in csv.DictReader(sales_file):
            total += Decimal(row["amount"])

    return {"total": int(total) if total == total.to_integral_value() else float(total)}
