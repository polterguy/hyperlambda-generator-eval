import csv

from runtime import HttpError, path


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    try:
        with open(filename, newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        if not rows:
            raise HttpError(400, "The CSV file contains no data rows.")
        total = sum(float(row["amount"]) for row in rows)
        return {"avg_amount": int(total / len(rows))}
    except HttpError:
        raise
    except (OSError, KeyError, ValueError, TypeError) as exc:
        raise HttpError(400, "The CSV file could not be read or contains invalid amounts.") from exc
