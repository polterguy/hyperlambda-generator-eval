import csv

from runtime import HttpError, path


def handle(args, request, response):
    try:
        f = open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"), newline="", encoding="utf-8")
    except OSError:
        raise HttpError(404, "CSV file not found")

    count = 0
    with f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                amount = float(row["amount"])
            except (TypeError, ValueError):
                continue
            if amount >= 100:
                count += 1

    return {"count": count}
