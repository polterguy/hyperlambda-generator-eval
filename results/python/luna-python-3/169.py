import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    categories = []
    seen = set()

    with open(filename, newline="", encoding="utf-8-sig") as csvfile:
        for row in csv.DictReader(csvfile):
            category = row["category"]
            if category not in seen:
                seen.add(category)
                categories.append(category)

    return categories
