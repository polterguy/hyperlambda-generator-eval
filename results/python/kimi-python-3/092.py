import csv
from runtime import path


def handle(args, request, response):
    counts = {}
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
              newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            dept = row["department"]
            counts[dept] = counts.get(dept, 0) + 1

    return [
        {"department": dept, "count": count}
        for dept, count in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ]
