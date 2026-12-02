import csv
import os
import sqlite3

from runtime import db_path, path


def handle(args, request, response):
    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/suppliers.csv"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with sqlite3.connect(db_path("generator_eval")) as connection:
        cursor = connection.execute("SELECT * FROM suppliers")
        headers = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

    with open(output_path, "w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(headers)
        writer.writerows(rows)

    with open(output_path, "r", encoding="utf-8", newline="") as saved:
        lines = sum(1 for _ in saved)

    return {"lines": lines}
