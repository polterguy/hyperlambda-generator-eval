import csv
import os
import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/suppliers.csv"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute("SELECT * FROM suppliers")
        headers = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

    with open(output_path, "w", newline="", encoding="utf-8") as output_file:
        writer = csv.writer(output_file)
        writer.writerow(headers)
        writer.writerows(rows)

    with open(output_path, "r", encoding="utf-8", newline="") as saved_file:
        lines = sum(1 for _ in saved_file)

    return {"lines": lines}
