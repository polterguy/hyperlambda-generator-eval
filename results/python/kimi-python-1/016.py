import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute('PRAGMA table_info("device_snapshots")')
        fields = [col[0] for col in cursor.description]
        return [dict(zip(fields, row)) for row in cursor.fetchall()]
    finally:
        conn.close()
