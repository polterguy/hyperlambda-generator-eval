import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"
    with open(path(filename), encoding="utf-8-sig", newline="") as file:
        count = sum(1 for row in csv.DictReader(file) if Decimal(row["amount"]) >= 100)
    return {"count": count}
