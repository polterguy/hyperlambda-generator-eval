import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            "SELECT ROUND(AVG(battery)) FROM device_snapshots WHERE site = ?",
            ("north",),
        ).fetchone()

    average = row[0]
    return {"average": int(average) if average is not None else None}
