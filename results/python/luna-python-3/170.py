import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    employees = []
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"),
              newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            if row.get("department") == "Engineering":
                employees.append({
                    "name": row.get("name"),
                    "salary": row.get("salary"),
                })
    return employees
