import csv
import html

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.csv")
    with open(csv_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        columns = ["name", "age", "city"]
        rows = [
            [html.escape(row[column] or "", quote=True) for column in columns]
            for row in reader
        ]

    parts = ["<table><tr>"]
    parts.extend(f"<th>{column}</th>" for column in columns)
    parts.append("</tr>")
    for row in rows:
        parts.append("<tr>")
        parts.extend(f"<td>{value}</td>" for value in row)
        parts.append("</tr>")
    parts.append("</table>")

    return {"html": "".join(parts)}
