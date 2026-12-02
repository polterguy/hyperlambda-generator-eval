import csv
import os
import sqlite3

from runtime import HttpError, path, db_path, log


def handle(args, request, response):
    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/suppliers.csv"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    try:
        with sqlite3.connect(db_path("generator_eval")) as connection:
            cursor = connection.execute("SELECT * FROM suppliers")
            headers = [column[0] for column in cursor.description]
            rows = cursor.fetchall()

        with open(output_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(headers)
            writer.writerows(rows)

        with open(output_path, "r", encoding="utf-8") as file:
            lines = len(file.read().splitlines())

        return {"lines": lines}
    except sqlite3.Error as exc:
        log("error", "Failed to export suppliers", error=str(exc))
        raise HttpError(500, "Failed to export suppliers")
