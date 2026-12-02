import csv

from runtime import path


def handle(args, request, response):
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"
    with open(path(filename), encoding="utf-8-sig", newline="") as file:
        return [
            {"name": row["name"], "salary": row["salary"]}
            for row in csv.DictReader(file)
            if row["department"] == "Engineering"
        ]
