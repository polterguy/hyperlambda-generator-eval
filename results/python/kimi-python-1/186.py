import csv

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.csv")

    try:
        with open(csv_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            records = list(reader)
    except FileNotFoundError:
        raise HttpError(404, "CSV file not found")

    parts = ["<table>"]
    parts.append("<tr><th>name</th><th>age</th><th>city</th></tr>")
    for record in records:
        parts.append(
            "<tr><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                record["name"], record["age"], record["city"]
            )
        )
    parts.append("</table>")

    return {"html": "".join(parts)}
