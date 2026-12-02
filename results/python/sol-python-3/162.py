import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    totals = {}
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"
    with open(path(filename), encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            department = row["department"]
            totals[department] = totals.get(department, Decimal(0)) + Decimal(
                row["salary"]
            )

    return [
        {
            "department": department,
            "total_salary": int(total) if total == total.to_integral_value() else float(total),
        }
        for department, total in totals.items()
    ]
