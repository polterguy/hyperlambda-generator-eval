import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            'SELECT CAST(AVG("battery") AS INTEGER) FROM "device_snapshots" WHERE "site" = ?',
            ("north",),
        ).fetchone()
    finally:
        conn.close()

    return {"average": row[0] if row and row[0] is not None else 0}
