import csv
from fractions import Fraction

from runtime import HttpError, path


def handle(args, request, response):
    total = Fraction(0)
    count = 0

    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as sales:
        for row in csv.DictReader(sales):
            total += Fraction(row["amount"].strip())
            count += 1

    if count == 0:
        raise HttpError(422, "Cannot calculate an average because sales.csv has no data rows.")

    return {"avg_amount": int(total / count)}
