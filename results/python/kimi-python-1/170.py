import csv

from runtime import HttpError, path, virtual, db_path, log

CSV_VIRTUAL_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"


def _to_number(value):
    if value is None:
        return None
    text = value.strip()
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return value


def handle(args, request, response):
    real_path = path(CSV_VIRTUAL_PATH)
    employees = []
    try:
        with open(real_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if (row.get("department") or "").strip() == "Engineering":
                    employees.append({
                        "name": row.get("name"),
                        "salary": _to_number(row.get("salary")),
                    })
    except FileNotFoundError:
        raise HttpError(404, "employees.csv not found")
    return employees
