import base64
import binascii
import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    for name in ("filename", "content"):
        if not isinstance(args.get(name), str):
            raise HttpError(400, f"{name} must be a string")

    try:
        payload = base64.b64decode(args["content"], validate=True)
    except (binascii.Error, ValueError):
        raise HttpError(400, "content must be valid base64") from None

    try:
        args["filename"].encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "filename must be valid Unicode") from None

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            with closing(connection.execute(
                """
                INSERT INTO attachments (filename, payload)
                VALUES (?, ?)
                RETURNING attachment_id
                """,
                (args["filename"], payload),
            )) as cursor:
                (attachment_id,) = cursor.fetchone()

            (size,) = connection.execute(
                "SELECT length(payload) FROM attachments WHERE attachment_id = ?",
                (attachment_id,),
            ).fetchone()

    return {"id": attachment_id, "size": size}
