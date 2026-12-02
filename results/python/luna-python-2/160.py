import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    total = 0.0

    try:
        with open(filename, "r", newline="", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)
            if not reader.fieldnames or "amount" not in reader.fieldnames:
                raise HttpError(400, 'CSV file is missing the "amount" column')

            for row in reader:
                try:
                    total += float(row["amount"])
                except (TypeError, ValueError):
                    raise HttpError(400, 'CSV file contains an invalid "amount" value')

    except HttpError:
        raise
    except OSError:
        raise HttpError(500, "Could not read the CSV file")

    return {"total": int(total) if total.is_integer() else total}
