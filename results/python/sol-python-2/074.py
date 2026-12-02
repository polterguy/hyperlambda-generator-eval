import csv
import sqlite3
from contextlib import closing

from runtime import db_path, path


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/suppliers.csv")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        cursor = connection.execute("SELECT * FROM suppliers")
        with open(filename, "w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(column[0] for column in cursor.description)
            writer.writerows(cursor)

    with open(filename, "r", encoding="utf-8", newline="") as saved:
        return {"lines": sum(1 for _ in saved)}
