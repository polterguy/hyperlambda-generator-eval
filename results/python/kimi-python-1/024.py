import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute(
            """
            SELECT filename, COALESCE(length(payload), 0) AS bytes
            FROM attachments
            ORDER BY attachment_id ASC
            """
        ).fetchall()
    finally:
        conn.close()

    return [{"filename": filename, "bytes": size} for filename, size in rows]
