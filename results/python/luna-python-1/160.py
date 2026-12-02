import csv

from runtime import path


def handle(args, request, response):
    total = 0.0
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"), newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            total += float(row["amount"])
    return {"total": total}
