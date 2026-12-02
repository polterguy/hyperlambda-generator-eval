import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as source:
        total = sum((Decimal(row["salary"]) for row in csv.DictReader(source)), Decimal(0))

    return {
        "payroll_total": int(total) if total == total.to_integral_value() else float(total)
    }
