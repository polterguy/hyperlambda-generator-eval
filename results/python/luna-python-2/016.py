from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute('PRAGMA table_info("device_snapshots")').fetchall()
        return [
            {
                "cid": row[0],
                "name": row[1],
                "type": row[2],
                "notnull": row[3],
                "dflt_value": row[4],
                "pk": row[5],
            }
            for row in rows
        ]
    finally:
        conn.close()
