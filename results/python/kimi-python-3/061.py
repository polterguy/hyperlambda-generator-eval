import csv

from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")

    totals = {}
    try:
        with open(real_path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                department = (row.get("department") or "").strip()
                raw_salary = (row.get("salary") or "").strip()
                if not raw_salary:
                    continue
                try:
                    salary = float(raw_salary)
                except ValueError:
                    continue
                totals[department] = totals.get(department, 0.0) + salary
    except FileNotFoundError:
        raise HttpError(404, "staff.csv not found")

    result = []
    for department, payroll in totals.items():
        if payroll == int(payroll):
            payroll = int(payroll)
        result.append({"team": department, "payroll": payroll})

    result.sort(key=lambda entry: entry["payroll"], reverse=True)
    return result
