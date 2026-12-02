import csv

from runtime import path


def handle(args, request, response):
    employees = []
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"),
              newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["department"] == "Engineering":
                employees.append({"name": row["name"], "salary": row["salary"]})
    return employees
