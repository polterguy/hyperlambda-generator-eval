import csv
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    categories = []
    seen = set()

    try:
        with open(file_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None or "category" not in reader.fieldnames:
                raise HttpError(400, 'CSV file has no "category" column')
            for row in reader:
                value = row.get("category")
                if value is not None and value not in seen:
                    seen.add(value)
                    categories.append(value)
    except FileNotFoundError:
        raise HttpError(404, "CSV file not found")

    return categories
