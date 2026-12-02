import csv
import sqlite3
from contextlib import closing

from runtime import db_path, path


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/suppliers.csv")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with closing(connection.execute("SELECT * FROM suppliers")) as rows:
            with open(filename, "w", encoding="utf-8", newline="") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(column[0] for column in rows.description)
                writer.writerows(rows)

    with open(filename, "r", encoding="utf-8", newline="") as csv_file:
        return {"lines": sum(1 for _ in csv_file)}
