import csv
from html import escape

from runtime import path


def handle(args, request, response):
    columns = ("name", "age", "city")
    markup = ["<table><tr>"]
    markup.extend(f"<th>{column}</th>" for column in columns)
    markup.append("</tr>")

    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.csv"),
        encoding="utf-8-sig",
        newline="",
    ) as csv_file:
        for record in csv.DictReader(csv_file):
            markup.append("<tr>")
            markup.extend(f"<td>{escape(record[column])}</td>" for column in columns)
            markup.append("</tr>")

    markup.append("</table>")
    return {"html": "".join(markup)}
