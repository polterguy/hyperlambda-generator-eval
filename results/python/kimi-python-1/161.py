import csv

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    count = 0
    try:
        with open(file_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                raw = (row.get("amount") or "").strip()
                if not raw:
                    continue
                try:
                    amount = float(raw)
                except ValueError:
                    continue
                if amount >= 100:
                    count += 1
    except FileNotFoundError:
        raise HttpError(404, "sales.csv not found")

    return {"count": count}
