import sqlite3

from runtime import db_path


def handle(args, request, response):
    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = connection.execute('PRAGMA table_info("device_snapshots")').fetchall()
        fields = ("cid", "name", "type", "notnull", "dflt_value", "pk")
        return [dict(zip(fields, row)) for row in rows]
    finally:
        connection.close()
