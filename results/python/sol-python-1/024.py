import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        rows = connection.execute(
            """
            SELECT filename, length(CAST(payload AS BLOB)) AS bytes
            FROM attachments
            ORDER BY attachment_id ASC
            """
        )
        return [{"filename": filename, "bytes": size} for filename, size in rows]
