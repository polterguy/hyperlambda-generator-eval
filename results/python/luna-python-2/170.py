import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv")
    with open(file_path, newline="", encoding="utf-8") as csvfile:
        employees = csv.DictReader(csvfile)
        return [
            {"name": employee["name"], "salary": employee["salary"]}
            for employee in employees
            if employee["department"] == "Engineering"
        ]
