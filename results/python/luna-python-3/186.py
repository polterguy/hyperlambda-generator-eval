import csv
from html import escape

from runtime import path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.csv")

    rows = []
    with open(file_path, newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        for record in reader:
            rows.append(
                "<tr>"
                + "".join(
                    f"<td>{escape(record.get(column) or '')}</td>"
                    for column in ("name", "age", "city")
                )
                + "</tr>"
            )

    header = "<tr><th>name</th><th>age</th><th>city</th></tr>"
    return {"html": "<table>" + header + "".join(rows) + "</table>"}
