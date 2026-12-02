import csv
from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv")

    totals = {}
    try:
        with open(real_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                department = row["department"]
                raw_salary = (row["salary"] or "").strip()
                try:
                    salary = float(raw_salary)
                except ValueError:
                    raise HttpError(400, f"Invalid salary value: {raw_salary!r}")
                if salary.is_integer():
                    salary = int(salary)
                totals[department] = totals.get(department, 0) + salary
    except FileNotFoundError:
        raise HttpError(404, "employees.csv not found")

    return [
        {"department": department, "total_salary": total}
        for department, total in totals.items()
    ]
