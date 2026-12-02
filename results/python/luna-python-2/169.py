import csv

from runtime import HttpError, path


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    try:
        with open(filename, newline="", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)
            if reader.fieldnames is None or "category" not in reader.fieldnames:
                raise HttpError(400, 'CSV file is missing the "category" column')

            categories = []
            seen = set()
            for row in reader:
                category = row["category"]
                if category not in seen:
                    seen.add(category)
                    categories.append(category)
            return categories
    except HttpError:
        raise
    except OSError:
        raise HttpError(500, "Unable to read the CSV file")
