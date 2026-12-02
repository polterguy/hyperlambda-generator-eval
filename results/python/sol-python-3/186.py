import csv
from html import escape

from runtime import path


def handle(args, request, response):
    columns = ("name", "age", "city")
    rows = ["<table>", "<tr>" + "".join(f"<th>{column}</th>" for column in columns) + "</tr>"]

    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as file:
        for record in csv.DictReader(file):
            cells = "".join(f"<td>{escape(record[column] or '')}</td>" for column in columns)
            rows.append(f"<tr>{cells}</tr>")

    rows.append("</table>")
    return {"html": "\n".join(rows)}
