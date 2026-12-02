import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    count = 0
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"), newline="", encoding="utf-8") as csvfile:
        for row in csv.DictReader(csvfile):
            try:
                if float(row["amount"]) >= 100:
                    count += 1
            except (KeyError, TypeError, ValueError):
                continue
    return {"count": count}
