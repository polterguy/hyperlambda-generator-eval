import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    try:
        f = open(file_path, newline="", encoding="utf-8")
    except FileNotFoundError:
        raise HttpError(404, "sales.csv not found")

    categories = []
    seen = set()
    with f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or "category" not in reader.fieldnames:
            raise HttpError(400, 'CSV file has no "category" column')
        for row in reader:
            value = row.get("category")
            if value is not None and value not in seen:
                seen.add(value)
                categories.append(value)

    return categories
