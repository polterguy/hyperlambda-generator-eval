import csv
from html import escape

from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.csv"), newline="", encoding="utf-8") as file:
        rows = csv.DictReader(file)
        html = ["<table>", "<tr><th>name</th><th>age</th><th>city</th></tr>"]
        for row in rows:
            html.append(
                "<tr>"
                f"<td>{escape(row['name'])}</td>"
                f"<td>{escape(row['age'])}</td>"
                f"<td>{escape(row['city'])}</td>"
                "</tr>"
            )
        html.append("</table>")

    return {"html": "".join(html)}
