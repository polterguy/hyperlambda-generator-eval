import csv
from collections import Counter

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")

    counts = Counter()
    try:
        with open(real_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                counts[row["department"]] += 1
    except FileNotFoundError:
        raise HttpError(404, "File not found: /modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    except KeyError:
        raise HttpError(500, 'CSV file is missing the "department" column')

    result = [
        {"department": department, "count": count}
        for department, count in counts.items()
    ]
    result.sort(key=lambda entry: (-entry["count"], entry["department"]))

    return result
