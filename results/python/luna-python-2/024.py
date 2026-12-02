from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute(
            """
            SELECT filename, length(payload) AS bytes
            FROM attachments
            ORDER BY attachment_id ASC
            """
        ).fetchall()
        return [{"filename": filename, "bytes": size} for filename, size in rows]
    finally:
        conn.close()
