import base64
import binascii
import sqlite3

from runtime import HttpError, db_path, log


def handle(args, request, response):
    filename = args.get("filename")
    content = args.get("content")

    if not isinstance(filename, str):
        raise HttpError(400, "missing or invalid argument: filename")
    if not isinstance(content, str):
        raise HttpError(400, "missing or invalid argument: content")

    try:
        payload = base64.b64decode(content, validate=True)
    except (binascii.Error, ValueError):
        raise HttpError(400, "content is not valid base64")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "INSERT INTO attachments (filename, payload) VALUES (?, ?)",
            (filename, payload),
        )
        attachment_id = cur.lastrowid
        row = conn.execute(
            "SELECT LENGTH(payload) FROM attachments WHERE attachment_id = ?",
            (attachment_id,),
        ).fetchone()
        conn.commit()
    except sqlite3.Error as exc:
        conn.rollback()
        log("error", "failed to insert attachment", error=str(exc))
        raise HttpError(500, "failed to store attachment")
    finally:
        conn.close()

    log("info", "stored attachment", id=attachment_id, size=row[0])
    return {"id": attachment_id, "size": row[0]}
