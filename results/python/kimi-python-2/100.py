import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            'SELECT ROUND(AVG("battery")) FROM "device_snapshots" WHERE "site" = ?',
            ("north",),
        ).fetchone()
    finally:
        conn.close()

    average = row[0] if row else None
    return {"average": int(average) if average is not None else None}
