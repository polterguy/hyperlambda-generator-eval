import base64
import binascii
import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = args.get("filename")
    content = args.get("content")

    if not isinstance(filename, str):
        raise HttpError(400, "missing or invalid argument: filename")
    if not isinstance(content, str):
        raise HttpError(400, "missing or invalid argument: content")

    try:
        payload = base64.b64decode(content)
    except (binascii.Error, ValueError):
        raise HttpError(400, "content is not valid base64")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "INSERT INTO attachments (filename, payload) VALUES (?, ?)",
            (filename, sqlite3.Binary(payload)),
        )
        row_id = cur.lastrowid
        row = conn.execute(
            "SELECT length(payload) FROM attachments WHERE attachment_id = ?",
            (row_id,),
        ).fetchone()
        conn.commit()
    finally:
        conn.close()

    if row is None:
        raise HttpError(500, "failed to store attachment")

    log("info", "attachment stored", id=row_id, size=row[0])
    return {"id": row_id, "size": row[0]}
