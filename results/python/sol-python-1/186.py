import csv
from html import escape

from runtime import path


def handle(args, request, response):
    columns = ("name", "age", "city")
    parts = ["<table><tr>"]
    parts.extend(f"<th>{column}</th>" for column in columns)
    parts.append("</tr>")

    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as file:
        for record in csv.DictReader(file):
            parts.append("<tr>")
            parts.extend(f"<td>{escape(record[column])}</td>" for column in columns)
            parts.append("</tr>")

    parts.append("</table>")
    return {"html": "".join(parts)}
