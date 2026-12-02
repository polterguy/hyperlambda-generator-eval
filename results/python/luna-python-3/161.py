import csv

from runtime import HttpError, path


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    count = 0

    try:
        with open(filename, newline="", encoding="utf-8-sig") as file:
            for row in csv.DictReader(file):
                if float(row["amount"]) >= 100:
                    count += 1
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise HttpError(500, "Could not read or parse sales.csv") from exc

    return {"count": count}
