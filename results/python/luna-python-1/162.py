import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    totals = {}

    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/employees.csv"),
        "r",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        reader = csv.DictReader(file)
        for row in reader:
            department = row["department"]
            salary = float(row["salary"])
            if salary.is_integer():
                salary = int(salary)
            totals[department] = totals.get(department, 0) + salary

    return [
        {"department": department, "total_salary": total}
        for department, total in totals.items()
    ]
