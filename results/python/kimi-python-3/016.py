import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute("PRAGMA table_info(device_snapshots)")
        columns = [
            {
                "cid": row[0],
                "name": row[1],
                "type": row[2],
                "notnull": row[3],
                "dflt_value": row[4],
                "pk": row[5],
            }
            for row in cursor.fetchall()
        ]
    finally:
        conn.close()
    return columns
