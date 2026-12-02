import csv

from runtime import path


def handle(args, request, response):
    categories = []
    seen = set()
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"),
              newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            category = row["category"]
            if category not in seen:
                seen.add(category)
                categories.append(category)
    return categories
