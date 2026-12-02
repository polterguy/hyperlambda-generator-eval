import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    for name in ("limit", "offset"):
        value = args.get(name)
        if type(value) is not int or not 0 <= value <= 2**63 - 1:
            raise HttpError(400, f"{name} must be a non-negative 64-bit integer.")

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT AlbumId, Title
            FROM Album
            ORDER BY AlbumId ASC
            LIMIT ? OFFSET ?
            """,
            (args["limit"], args["offset"]),
        )
        return [dict(row) for row in rows]
