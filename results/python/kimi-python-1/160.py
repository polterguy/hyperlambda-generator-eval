import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    total = 0.0
    try:
        with open(real_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                amount = row.get("amount")
                if amount is None or amount == "":
                    continue
                total += float(amount)
    except FileNotFoundError:
        raise HttpError(404, "sales.csv not found")
    except ValueError as e:
        raise HttpError(400, f"Invalid amount value: {e}")

    if total.is_integer():
        total = int(total)

    return {"total": total}
