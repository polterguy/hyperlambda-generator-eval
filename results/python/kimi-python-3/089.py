import csv

from runtime import HttpError, path


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")

    try:
        f = open(csv_path, newline="", encoding="utf-8")
    except OSError:
        raise HttpError(404, "CSV file not found")

    total = 0.0
    with f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or "salary" not in reader.fieldnames:
            raise HttpError(400, 'CSV file has no "salary" column')
        for row in reader:
            raw = (row.get("salary") or "").strip()
            if not raw:
                continue
            try:
                total += float(raw)
            except ValueError:
                raise HttpError(400, f"Invalid salary value: {raw}")

    if total == int(total):
        total = int(total)

    return {"payroll_total": total}
