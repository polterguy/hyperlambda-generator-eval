from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    limit = args.get("limit")
    offset = args.get("offset")

    if type(limit) is not int or limit < 0:
        raise HttpError(400, "limit must be a non-negative integer")
    if type(offset) is not int or offset < 0:
        raise HttpError(400, "offset must be a non-negative integer")

    with sqlite3.connect(db_path("chinook")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT AlbumId, Title
            FROM Album
            ORDER BY AlbumId ASC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()

    return [dict(row) for row in rows]
