import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv")

    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except FileNotFoundError:
        raise HttpError(400, "employees.csv not found")

    top_earner = None
    highest_salary = None

    for row in rows:
        salary_value = (row.get("salary") or "").strip()
        if not salary_value:
            continue
        try:
            salary = float(salary_value)
        except ValueError:
            continue
        if highest_salary is None or salary > highest_salary:
            highest_salary = salary
            top_earner = row.get("name")

    return {"top_earner": top_earner}
