import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    album_id = args.get("albumId")
    if type(album_id) is not int:
        raise HttpError(400, "albumId must be an integer")

    if not -(2**63) <= album_id < 2**63:
        return {"average": None}

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        average, = connection.execute(
            """
            SELECT CAST(AVG("Milliseconds") AS INTEGER)
            FROM "Track"
            WHERE "AlbumId" = ?
            """,
            (album_id,),
        ).fetchone()

    return {"average": average}
