import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                try:
                    amount = float(row["amount"])
                except (TypeError, ValueError):
                    continue
                if amount >= 100:
                    count += 1
    except FileNotFoundError:
        raise HttpError(404, "sales.csv not found")

    return {"count": count}
