import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    totals = {}

    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
              newline="", encoding="utf-8-sig") as csvfile:
        for row in csv.DictReader(csvfile):
            department = row["department"]
            totals[department] = totals.get(department, 0) + float(row["salary"])

    result = []
    for department, payroll in totals.items():
        if payroll.is_integer():
            payroll = int(payroll)
        result.append({"team": department, "payroll": payroll})

    return sorted(result, key=lambda entry: entry["payroll"], reverse=True)
