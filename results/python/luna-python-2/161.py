import csv
from runtime import path


def handle(args, request, response):
    count = 0
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"),
              newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if float(row["amount"]) >= 100:
                count += 1
    return {"count": count}
