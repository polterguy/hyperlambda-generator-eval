import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    artist_id = args.get("artistId")
    name = args.get("name")

    if not isinstance(artist_id, int) or isinstance(artist_id, bool):
        raise HttpError(400, "artistId must be an integer")
    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")

    with sqlite3.connect(db_path("chinook")) as connection:
        cursor = connection.execute(
            'UPDATE "Artist" SET "Name" = ? WHERE "ArtistId" = ?',
            (name, artist_id),
        )
        affected = cursor.rowcount

    return {"affected": affected}
