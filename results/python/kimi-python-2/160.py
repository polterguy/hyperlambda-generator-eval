import csv

from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    try:
        csv_file = open(real_path, newline="", encoding="utf-8-sig")
    except FileNotFoundError:
        raise HttpError(404, "The file sales.csv was not found")
    except OSError as exc:
        raise HttpError(500, f"Could not open sales.csv: {exc}")

    total = 0.0
    with csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames or "amount" not in reader.fieldnames:
            raise HttpError(500, 'The CSV file does not contain an "amount" column')
        for row_number, row in enumerate(reader, start=2):
            raw_value = (row.get("amount") or "").strip()
            if not raw_value:
                continue
            try:
                total += float(raw_value)
            except ValueError:
                raise HttpError(
                    500,
                    f'Invalid numeric value "{raw_value}" in the "amount" column '
                    f"at row {row_number}",
                )

    if total == int(total):
        total = int(total)

    return {"total": total}
