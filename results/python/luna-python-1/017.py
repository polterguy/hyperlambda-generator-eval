import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    try:
        with sqlite3.connect(db_path("generator_eval")) as conn:
            columns = conn.execute('PRAGMA table_info("shipment_lines")').fetchall()
    except sqlite3.Error:
        raise HttpError(500, "Unable to read shipment_lines table definition")

    if not columns:
        raise HttpError(404, "Table shipment_lines not found")

    return [
        {"name": row[1], "pk": row[5]}
        for row in sorted((row for row in columns if row[5] > 0), key=lambda row: row[5])
    ]
