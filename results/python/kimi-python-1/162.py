import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv")

    totals = {}
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                department = row["department"]
                try:
                    salary = float(row["salary"])
                except (TypeError, ValueError):
                    raise HttpError(400, f"Invalid salary value: {row.get('salary')!r}")
                totals[department] = totals.get(department, 0.0) + salary
    except FileNotFoundError:
        raise HttpError(404, "employees.csv not found")

    result = []
    for department, total in totals.items():
        if total == int(total):
            total = int(total)
        result.append({"department": department, "total_salary": total})

    return result
