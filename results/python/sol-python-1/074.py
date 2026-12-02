import csv
import sqlite3
from contextlib import closing

from runtime import db_path, path


def handle(args, request, response):
    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/suppliers.csv"
    )

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        rows = conn.execute('SELECT * FROM "suppliers"')
        with open(output_path, "w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(column[0] for column in rows.description)
            writer.writerows(rows)

    with open(output_path, "r", encoding="utf-8") as output:
        return {"lines": sum(1 for _ in output)}
