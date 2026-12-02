import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    counts = {}

    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"), newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            department = row["department"]
            counts[department] = counts.get(department, 0) + 1

    return [
        {"department": department, "count": count}
        for department, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]
