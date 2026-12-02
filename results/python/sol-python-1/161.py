import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as sales:
        count = sum(
            1 for row in csv.DictReader(sales) if Decimal(row["amount"]) >= 100
        )
    return {"count": count}
