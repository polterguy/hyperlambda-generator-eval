from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute('PRAGMA table_info("shipment_lines")').fetchall()
        if not rows:
            raise HttpError(404, "Table shipment_lines not found")
        return [
            {"name": row[1], "pk": row[5]}
            for row in sorted((row for row in rows if row[5] > 0), key=lambda row: row[5])
        ]
    finally:
        conn.close()
