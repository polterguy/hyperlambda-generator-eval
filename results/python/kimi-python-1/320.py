import base64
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
        payload = base64.b64decode(content, validate=True)
    except Exception:
        raise HttpError(400, "content is not valid base64")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "INSERT INTO attachments (filename, payload) VALUES (?, ?)",
            (filename, payload),
        )
        row_id = cur.lastrowid
        row = conn.execute(
            "SELECT length(payload) FROM attachments WHERE attachment_id = ?",
            (row_id,),
        ).fetchone()
        conn.commit()
    finally:
        conn.close()

    log("info", "attachment stored", attachment_id=row_id, filename=filename)

    return {"id": row_id, "size": row[0]}
