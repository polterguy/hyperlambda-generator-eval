import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        def columns(table):
            rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
            if not rows:
                raise HttpError(400, f"Table not found: {table}")
            return {row[1] for row in rows}

        shared = sorted(columns("products") & columns("shipment_lines"))
    finally:
        conn.close()

    return {"shared": shared}
