import base64
import binascii
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    filename = args.get("filename")
    content = args.get("content")

    if not isinstance(filename, str):
        raise HttpError(400, "filename must be a string")
    if not isinstance(content, str):
        raise HttpError(400, "content must be a string")

    try:
        payload = base64.b64decode(content, validate=True)
    except (binascii.Error, ValueError):
        raise HttpError(400, "content must be valid base64")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "INSERT INTO attachments (filename, payload) VALUES (?, ?)",
            (filename, payload),
        )
        attachment_id = cursor.lastrowid
        size = conn.execute(
            "SELECT length(payload) FROM attachments WHERE attachment_id = ?",
            (attachment_id,),
        ).fetchone()[0]
        conn.commit()
        return {"id": attachment_id, "size": size}
    finally:
        conn.close()
