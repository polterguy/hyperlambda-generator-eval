import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    totals = {}
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv")

    with open(filename, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            department = row["department"]
            salary = Decimal(row["salary"])
            totals[department] = totals.get(department, Decimal(0)) + salary

    return [
        {
            "department": department,
            "total_salary": int(total) if total == total.to_integral_value() else float(total),
        }
        for department, total in totals.items()
    ]
