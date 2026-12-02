import csv
import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute("SELECT * FROM suppliers")
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
    finally:
        conn.close()

    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/suppliers.csv")
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)

    with open(file_path, "r", encoding="utf-8") as f:
        lines = sum(1 for _ in f)

    return {"lines": lines}
