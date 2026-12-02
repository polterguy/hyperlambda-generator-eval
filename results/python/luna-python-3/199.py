from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    artist_id = args.get("artistId")
    name = args.get("name")

    if isinstance(artist_id, bool) or not isinstance(artist_id, int):
        raise HttpError(400, "artistId must be an integer")
    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")

    with sqlite3.connect(db_path("chinook")) as conn:
        cursor = conn.execute(
            'UPDATE "Artist" SET "Name" = ? WHERE "ArtistId" = ?',
            (name, artist_id),
        )
        affected = cursor.rowcount

    return {"affected": affected}
