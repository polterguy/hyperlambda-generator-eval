import csv

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv")

    try:
        with open(file_path, newline="", encoding="utf-8-sig") as csv_file:
            employees = csv.DictReader(csv_file)
            top_earner = max(employees, key=lambda employee: float(employee["salary"]))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise HttpError(400, "Unable to determine the highest-paid employee.") from exc

    return {"top_earner": top_earner["name"]}
