import csv

from runtime import path


def handle(args, request, response):
    total = 0.0
    count = 0
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"),
        newline="",
        encoding="utf-8",
    ) as f:
        for row in csv.DictReader(f):
            total += float(row["amount"])
            count += 1
    avg = total / count
    if avg == int(avg):
        avg = int(avg)
    return {"avg_amount": avg}
