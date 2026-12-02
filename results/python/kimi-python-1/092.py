import csv

from runtime import HttpError, path


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")

    counts = {}
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                department = row["department"]
                counts[department] = counts.get(department, 0) + 1
    except FileNotFoundError:
        raise HttpError(404, "staff.csv not found")

    result = [
        {"department": department, "count": count}
        for department, count in counts.items()
    ]
    result.sort(key=lambda entry: (-entry["count"], entry["department"]))

    return result
