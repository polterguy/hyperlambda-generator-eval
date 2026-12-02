import csv
from decimal import Decimal

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    total = Decimal(0)

    try:
        with open(file_path, newline="", encoding="utf-8-sig") as csv_file:
            reader = csv.DictReader(csv_file)
            if not reader.fieldnames or "salary" not in reader.fieldnames:
                raise HttpError(400, 'CSV is missing the "salary" column')

            for row in reader:
                try:
                    total += Decimal(row["salary"].strip())
                except (AttributeError, ArithmeticError, ValueError):
                    raise HttpError(400, "CSV contains an invalid salary")

    except OSError:
        raise HttpError(500, "Unable to read the CSV file")

    value = int(total) if total == total.to_integral_value() else float(total)
    return {"payroll_total": value}
