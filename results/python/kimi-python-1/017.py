import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute("PRAGMA table_info(shipment_lines)").fetchall()
    finally:
        conn.close()

    pk_columns = [
        {"name": row[1], "pk": row[5]}
        for row in rows
        if row[5] and row[5] > 0
    ]
    pk_columns.sort(key=lambda record: record["pk"])

    return pk_columns
