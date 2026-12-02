import csv
from decimal import Decimal

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"
    )
    totals = {}

    try:
        with open(file_path, newline="", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)
            required = {"department", "salary"}
            if not reader.fieldnames or not required.issubset(reader.fieldnames):
                raise HttpError(400, "CSV is missing required columns")

            for row in reader:
                department = row["department"]
                try:
                    salary = Decimal(row["salary"] or "0")
                except Exception:
                    raise HttpError(400, "CSV contains an invalid salary")

                totals[department] = totals.get(department, Decimal("0")) + salary
    except HttpError:
        raise
    except OSError:
        raise HttpError(500, "Could not read the CSV file")

    return [
        {
            "department": department,
            "total_salary": int(total) if total == total.to_integral_value() else float(total),
        }
        for department, total in totals.items()
    ]
