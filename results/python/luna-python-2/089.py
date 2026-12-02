import csv
from decimal import Decimal

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    total = Decimal("0")
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")

    with open(file_path, "r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames or "salary" not in reader.fieldnames:
            raise HttpError(400, "CSV file is missing the salary column")

        for row in reader:
            try:
                total += Decimal(row["salary"].strip())
            except (AttributeError, ArithmeticError, ValueError):
                raise HttpError(400, "CSV file contains an invalid salary value")

    numeric_total = int(total) if total == total.to_integral_value() else float(total)
    return {"payroll_total": numeric_total}
