import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"
    with open(path(filename), encoding="utf-8-sig", newline="") as file:
        top_earner = max(
            csv.DictReader(file),
            key=lambda row: Decimal(row["salary"]),
            default=None,
        )
    return {"top_earner": top_earner["name"] if top_earner is not None else None}
