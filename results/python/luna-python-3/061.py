import csv
from decimal import Decimal

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    totals = {}

    with open(filename, newline="", encoding="utf-8-sig") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            department = row["department"]
            salary = Decimal(row["salary"])
            totals[department] = totals.get(department, Decimal(0)) + salary

    entries = [
        {
            "team": department,
            "payroll": int(payroll) if payroll == payroll.to_integral_value() else float(payroll),
        }
        for department, payroll in totals.items()
    ]
    entries.sort(key=lambda entry: (-entry["payroll"], entry["team"]))
    return entries
