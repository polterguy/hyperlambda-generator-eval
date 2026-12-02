import csv

from runtime import HttpError, path, virtual, db_path, log


def _to_number(value):
    text = (value or "").strip()
    if not text:
        return 0
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            raise HttpError(400, f"Invalid salary value: {value!r}")


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv")

    totals = {}
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                department = (row.get("department") or "").strip()
                salary = _to_number(row.get("salary"))
                totals[department] = totals.get(department, 0) + salary
    except FileNotFoundError:
        raise HttpError(404, "employees.csv not found")

    return [
        {"department": department, "total_salary": total}
        for department, total in totals.items()
    ]
