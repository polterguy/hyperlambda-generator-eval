import base64
import binascii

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

    import sqlite3

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "INSERT INTO attachments (filename, payload) VALUES (?, ?)",
            (filename, payload),
        )
        attachment_id = cursor.lastrowid
        size = conn.execute(
            "SELECT length(payload) FROM attachments WHERE attachment_id = ?",
            (attachment_id,),
        ).fetchone()[0]

    return {"id": attachment_id, "size": size}
