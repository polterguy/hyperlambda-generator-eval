import csv
from runtime import path

CSV_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"


def handle(args, request, response):
    total = 0.0
    with open(path(CSV_FILE), newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total += float(row["salary"])
    if total.is_integer():
        total = int(total)
    return {"payroll_total": total}
