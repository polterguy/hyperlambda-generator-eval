import csv
from decimal import Decimal

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    payrolls = {}

    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
                  newline="", encoding="utf-8-sig") as csvfile:
            for row in csv.DictReader(csvfile):
                department = row["department"]
                salary = Decimal(row["salary"])
                payrolls[department] = payrolls.get(department, Decimal(0)) + salary
    except (OSError, KeyError, ValueError) as exc:
        raise HttpError(500, "Unable to read staff.csv") from exc

    entries = [
        {
            "team": department,
            "payroll": int(total) if total == total.to_integral_value() else float(total),
        }
        for department, total in payrolls.items()
    ]
    entries.sort(key=lambda entry: entry["payroll"], reverse=True)
    return entries
