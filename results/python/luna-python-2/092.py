import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    counts = {}

    try:
        with open(file_path, newline="", encoding="utf-8-sig") as csvfile:
            for row in csv.DictReader(csvfile):
                department = row["department"]
                counts[department] = counts.get(department, 0) + 1
    except (OSError, KeyError, csv.Error) as exc:
        raise HttpError(500, "Unable to read staff CSV") from exc

    return [
        {"department": department, "count": count}
        for department, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]
