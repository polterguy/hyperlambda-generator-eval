import csv
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    def parse_number(value):
        try:
            return int(value)
        except ValueError:
            return float(value)

    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            total = 0
            count = 0
            for row in reader:
                total += parse_number(row["amount"])
                count += 1
    except FileNotFoundError:
        raise HttpError(404, "sales.csv not found")
    except (KeyError, ValueError) as e:
        raise HttpError(400, "invalid CSV data: %s" % e)

    if count == 0:
        raise HttpError(400, "no rows found in sales.csv")

    avg_amount = int(total / count)
    return {"avg_amount": avg_amount}
