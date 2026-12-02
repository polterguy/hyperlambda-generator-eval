import csv
import html

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.csv")

    with open(csv_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        records = list(reader)

    lines = ["<table>"]
    lines.append("<tr><th>name</th><th>age</th><th>city</th></tr>")
    for record in records:
        name = html.escape(record.get("name", "") or "")
        age = html.escape(record.get("age", "") or "")
        city = html.escape(record.get("city", "") or "")
        lines.append(f"<tr><td>{name}</td><td>{age}</td><td>{city}</td></tr>")
    lines.append("</table>")

    return {"html": "\n".join(lines)}
