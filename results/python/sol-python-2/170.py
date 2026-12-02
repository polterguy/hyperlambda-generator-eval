import csv

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as file:
        return [
            {"name": row["name"], "salary": row["salary"]}
            for row in csv.DictReader(file)
            if row["department"] == "Engineering"
        ]
