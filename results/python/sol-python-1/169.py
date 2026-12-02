import csv

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as file:
        return list(dict.fromkeys(row["category"] for row in csv.DictReader(file)))
