import csv

from runtime import HttpError, path, virtual, db_path, log

CSV_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"


def handle(args, request, response):
    real_path = path(CSV_FILE)

    total = 0.0
    count = 0

    try:
        with open(real_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                amount = row.get("amount")
                if amount is None or amount == "":
                    continue
                total += float(amount)
                count += 1
    except FileNotFoundError:
        raise HttpError(404, "CSV file not found: " + CSV_FILE)
    except OSError as exc:
        raise HttpError(400, "Could not read CSV file: " + str(exc))

    if count == 0:
        raise HttpError(400, "CSV file contains no data rows")

    avg_amount = int(total / count)

    return {"avg_amount": avg_amount}
