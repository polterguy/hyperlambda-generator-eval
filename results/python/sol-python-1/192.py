import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    limit = args.get("limit")
    offset = args.get("offset")

    for name, value in (("limit", limit), ("offset", offset)):
        if type(value) is not int or not 0 <= value <= 2**63 - 1:
            raise HttpError(400, f"{name} must be a non-negative 64-bit integer")

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        rows = connection.execute(
            """
            SELECT "AlbumId", "Title"
            FROM "Album"
            ORDER BY "AlbumId" ASC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        )
        return [{"AlbumId": album_id, "Title": title} for album_id, title in rows]
