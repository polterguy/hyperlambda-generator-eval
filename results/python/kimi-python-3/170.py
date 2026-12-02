import csv
import os

from runtime import HttpError, path, virtual, db_path, log

CSV_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"


def handle(args, request, response):
    real_path = path(CSV_PATH)
    if not os.path.isfile(real_path):
        raise HttpError(404, "employees.csv not found")

    employees = []
    with open(real_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (row.get("department") or "") == "Engineering":
                employees.append({
                    "name": row.get("name"),
                    "salary": row.get("salary"),
                })

    return employees
