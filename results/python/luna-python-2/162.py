import csv

from runtime import path


def handle(args, request, response):
    totals = {}

    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"), newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            department = row["department"]
            totals[department] = totals.get(department, 0) + float(row["salary"])

    return [
        {
            "department": department,
            "total_salary": int(total) if total.is_integer() else total,
        }
        for department, total in totals.items()
    ]
