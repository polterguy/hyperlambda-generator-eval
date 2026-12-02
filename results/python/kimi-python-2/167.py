import csv
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv")

    top_earner = None
    top_salary = None

    try:
        with open(csv_path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row or row.get("name") is None:
                    continue
                raw_salary = (row.get("salary") or "").strip()
                if not raw_salary:
                    continue
                try:
                    salary = float(raw_salary.replace(",", "").replace("$", ""))
                except ValueError:
                    continue
                if top_salary is None or salary > top_salary:
                    top_salary = salary
                    top_earner = row["name"]
    except FileNotFoundError:
        raise HttpError(404, "employees.csv not found")

    if top_earner is None:
        raise HttpError(422, "No employee salary data found in the CSV file")

    return {"top_earner": top_earner}
