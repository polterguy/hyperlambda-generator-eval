import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as sales:
        count = sum(Decimal(row["amount"]) >= 100 for row in csv.DictReader(sales))
    return {"count": count}
