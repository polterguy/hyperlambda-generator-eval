import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    totals = {}
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
                  newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                department = row["department"]
                try:
                    salary = float(row["salary"])
                except (TypeError, ValueError):
                    raise HttpError(400, "invalid salary value in CSV")
                totals[department] = totals.get(department, 0.0) + salary
    except FileNotFoundError:
        raise HttpError(400, "staff.csv not found")

    result = []
    for department, payroll in totals.items():
        if payroll == int(payroll):
            payroll = int(payroll)
        result.append({"team": department, "payroll": payroll})

    result.sort(key=lambda entry: entry["payroll"], reverse=True)
    return result
