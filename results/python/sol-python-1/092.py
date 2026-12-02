import csv
from collections import Counter

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as staff_file:
        counts = Counter(row["department"] for row in csv.DictReader(staff_file))

    return [
        {"department": department, "count": count}
        for department, count in sorted(
            counts.items(), key=lambda item: (-item[1], item[0])
        )
    ]
