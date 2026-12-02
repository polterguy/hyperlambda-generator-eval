import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            """
            SELECT filename, length(CAST(payload AS BLOB)) AS bytes
            FROM attachments
            ORDER BY attachment_id ASC
            """
        )
        return [
            {"filename": filename, "bytes": size}
            for filename, size in cursor.fetchall()
        ]
    except sqlite3.Error as exc:
        log("error", "failed to read attachments table", error=str(exc))
        raise HttpError(500, "Failed to read attachments")
    finally:
        conn.close()
