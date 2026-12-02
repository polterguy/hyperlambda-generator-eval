import csv
from decimal import Decimal, InvalidOperation

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    try:
        with open(filename, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames or "amount" not in reader.fieldnames:
                raise HttpError(400, 'CSV file must contain an "amount" column')

            amounts = []
            for row in reader:
                try:
                    amounts.append(Decimal(row["amount"]))
                except (InvalidOperation, TypeError, KeyError):
                    raise HttpError(400, 'CSV file contains an invalid "amount" value')
    except OSError:
        raise HttpError(500, "Unable to read the CSV file")

    if not amounts:
        raise HttpError(400, "CSV file contains no rows")

    return {"avg_amount": int(sum(amounts) / len(amounts))}
