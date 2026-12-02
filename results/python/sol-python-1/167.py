import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as file:
        employee = max(
            csv.DictReader(file),
            key=lambda row: Decimal(row["salary"]),
            default=None,
        )
    return {"top_earner": employee["name"] if employee is not None else None}
