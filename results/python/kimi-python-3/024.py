import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute(
            'SELECT "filename", "payload" FROM "attachments" ORDER BY "attachment_id" ASC'
        ).fetchall()
    finally:
        conn.close()

    result = []
    for filename, payload in rows:
        if payload is None:
            size = 0
        elif isinstance(payload, (bytes, bytearray, memoryview)):
            size = len(payload)
        else:
            size = len(str(payload).encode("utf-8"))
        result.append({"filename": filename, "bytes": size})

    return result
