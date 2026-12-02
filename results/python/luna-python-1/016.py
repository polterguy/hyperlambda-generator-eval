from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        rows = conn.execute('PRAGMA table_info("device_snapshots")').fetchall()

    fields = ("cid", "name", "type", "notnull", "dflt_value", "pk")
    return [dict(zip(fields, row)) for row in rows]
