import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        (average,) = connection.execute(
            """
            SELECT CAST(ROUND(AVG(battery)) AS INTEGER)
            FROM device_snapshots
            WHERE site = ?
            """,
            ("north",),
        ).fetchone()
    return {"average": average}
