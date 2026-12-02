import csv

from runtime import HttpError, path


CSV_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"


def handle(args, request, response):
    real_path = path(CSV_PATH)
    total = 0
    try:
        with open(real_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None or "amount" not in reader.fieldnames:
                raise HttpError(400, 'CSV file has no "amount" column')
            for row in reader:
                value = (row.get("amount") or "").strip()
                if not value:
                    continue
                try:
                    total += int(value)
                except ValueError:
                    try:
                        total += float(value)
                    except ValueError:
                        raise HttpError(400, f'Invalid numeric amount: "{value}"')
    except FileNotFoundError:
        raise HttpError(404, f"File not found: {CSV_PATH}")
    return {"total": total}
