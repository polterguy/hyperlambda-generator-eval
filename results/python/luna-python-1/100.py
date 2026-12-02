from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            """
            SELECT CAST(ROUND(AVG(battery)) AS INTEGER)
            FROM device_snapshots
            WHERE site = ?
            """,
            ("north",),
        ).fetchone()

    return {"average": row[0]}
