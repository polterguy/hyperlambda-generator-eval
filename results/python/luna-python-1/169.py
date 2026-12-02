import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    categories = []
    seen = set()

    try:
        with open(filename, newline="", encoding="utf-8") as csvfile:
            for row in csv.DictReader(csvfile):
                category = row["category"]
                if category not in seen:
                    seen.add(category)
                    categories.append(category)
    except (OSError, KeyError, csv.Error) as exc:
        raise HttpError(500, "Could not read the sales CSV file") from exc

    return categories
