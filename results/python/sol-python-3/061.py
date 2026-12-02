import csv
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    payrolls = {}

    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as staff_file:
        for row in csv.DictReader(staff_file):
            team = row["department"]
            payrolls[team] = payrolls.get(team, Decimal(0)) + Decimal(row["salary"])

    return [
        {
            "team": team,
            "payroll": int(total) if total == total.to_integral_value() else float(total),
        }
        for team, total in sorted(payrolls.items(), key=lambda item: item[1], reverse=True)
    ]
