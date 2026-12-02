import csv

from runtime import HttpError, path


def handle(args, request, response):
    if "top_earner" not in args:
        raise HttpError(400, "Missing required argument: top_earner")

    try:
        limit = float(args["top_earner"])
    except (TypeError, ValueError):
        raise HttpError(400, "top_earner must be a number")

    employees_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"
    )

    best_name = None
    best_salary = None

    with open(employees_path, newline="", encoding="utf-8-sig") as csvfile:
        for row in csv.DictReader(csvfile):
            try:
                salary = float(row["salary"].strip().replace(",", "").replace("$", ""))
            except (KeyError, AttributeError, ValueError):
                continue

            if salary < limit and (best_salary is None or salary > best_salary):
                best_salary = salary
                best_name = row.get("name")

    return best_name
