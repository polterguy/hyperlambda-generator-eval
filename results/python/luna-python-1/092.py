import csv
from collections import Counter

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    counts = Counter()
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"), newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            counts[row["department"]] += 1

    return [
        {"department": department, "count": count}
        for department, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]
