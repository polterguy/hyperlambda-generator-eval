import csv

from runtime import path


def handle(args, request, response):
    def to_number(value):
        value = (value or "").strip()
        try:
            return int(value)
        except ValueError:
            return float(value)

    total = 0
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
              newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            salary = row.get("salary")
            if salary is not None and salary.strip() != "":
                total += to_number(salary)

    return {"payroll_total": total}
