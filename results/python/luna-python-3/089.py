import csv
from decimal import Decimal

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    total = Decimal(0)

    try:
        with open(filename, newline="", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)
            if not reader.fieldnames or "salary" not in reader.fieldnames:
                raise HttpError(400, "CSV file must contain a salary column")
            for row in reader:
                total += Decimal(row["salary"].strip())
    except HttpError:
        raise
    except (OSError, ValueError, TypeError) as exc:
        raise HttpError(400, f"Unable to read salary data: {exc}")

    payroll_total = int(total) if total == total.to_integral_value() else float(total)
    return {"payroll_total": payroll_total}
