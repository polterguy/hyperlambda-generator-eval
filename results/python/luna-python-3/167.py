import csv

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv")

    with open(file_path, newline="", encoding="utf-8") as csv_file:
        employees = list(csv.DictReader(csv_file))

    if not employees:
        raise HttpError(404, "No employees found")

    try:
        top_earner = max(employees, key=lambda employee: float(employee["salary"]))
    except (KeyError, TypeError, ValueError):
        raise HttpError(400, "Employee data contains an invalid salary")

    return {"top_earner": top_earner["name"]}
