import csv
from collections import defaultdict
from decimal import Decimal

from runtime import path


def handle(args, request, response):
    totals = defaultdict(Decimal)
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as staff:
        for row in csv.DictReader(staff):
            totals[row["department"]] += Decimal(row["salary"])

    return [
        {
            "team": team,
            "payroll": int(total) if total == total.to_integral_value() else float(total),
        }
        for team, total in sorted(totals.items(), key=lambda item: item[1], reverse=True)
    ]
