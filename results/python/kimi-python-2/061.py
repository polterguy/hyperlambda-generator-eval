import csv

from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")

    totals = {}
    try:
        with open(real_path, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                department = row["department"]
                salary = row["salary"]
                try:
                    amount = int(salary)
                except ValueError:
                    amount = float(salary)
                totals[department] = totals.get(department, 0) + amount
    except FileNotFoundError:
        raise HttpError(404, "staff.csv not found")
    except (KeyError, ValueError) as exc:
        raise HttpError(400, f"Malformed CSV file: {exc}")

    return [
        {"team": department, "payroll": payroll}
        for department, payroll in sorted(
            totals.items(), key=lambda item: item[1], reverse=True
        )
    ]
