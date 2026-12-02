import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    album_id = args.get("albumId")
    if type(album_id) is not int:
        raise HttpError(400, "albumId must be an integer.")

    if not -(2**63) <= album_id < 2**63:
        raise HttpError(404, "No tracks found for this albumId.")

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        total, count = connection.execute(
            """
            SELECT SUM("Milliseconds"), COUNT("Milliseconds")
            FROM "Track"
            WHERE "AlbumId" = ?
            """,
            (album_id,),
        ).fetchone()

    if count == 0:
        raise HttpError(404, "No tracks with a duration found for this albumId.")

    return {"average": total // count}
