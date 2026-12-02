import sqlite3

from runtime import db_path


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        rows = conn.execute(
            """
            SELECT filename, length(payload) AS bytes
            FROM attachments
            ORDER BY attachment_id ASC
            """
        ).fetchall()

    return [{"filename": filename, "bytes": size} for filename, size in rows]
