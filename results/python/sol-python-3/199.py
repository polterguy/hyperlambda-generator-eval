import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    artist_id = args.get("artistId")
    name = args.get("name")

    if type(artist_id) is not int or not -(2**63) <= artist_id < 2**63:
        raise HttpError(400, "artistId must be a signed 64-bit integer.")
    if not isinstance(name, str):
        raise HttpError(400, "name must be a string.")

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        with connection:
            cursor = connection.execute(
                'UPDATE "Artist" SET "Name" = ? WHERE "ArtistId" = ?',
                (name, artist_id),
            )
            affected = cursor.rowcount

    return {"affected": affected}
