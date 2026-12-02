import csv
from html import escape

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.csv")

    try:
        csv_file = open(csv_path, newline="", encoding="utf-8")
    except OSError:
        raise HttpError(404, "CSV file not found")

    with csv_file:
        rows = list(csv.reader(csv_file))

    # Skip the header row if the file starts with one.
    if rows and [cell.strip().lower() for cell in rows[0][:3]] == ["name", "age", "city"]:
        rows = rows[1:]

    parts = ["<table>"]
    parts.append("<tr><th>name</th><th>age</th><th>city</th></tr>")

    for row in rows:
        if not row:
            continue
        name = row[0] if len(row) > 0 else ""
        age = row[1] if len(row) > 1 else ""
        city = row[2] if len(row) > 2 else ""
        parts.append(
            "<tr><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                escape(name), escape(age), escape(city)
            )
        )

    parts.append("</table>")

    log("info", "Built HTML table from people.csv", records=len(rows))
    return {"html": "\n".join(parts)}
