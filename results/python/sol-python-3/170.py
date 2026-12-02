import csv

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as source:
        return [
            {"name": row["name"], "salary": row["salary"]}
            for row in csv.DictReader(source)
            if row["department"] == "Engineering"
        ]
