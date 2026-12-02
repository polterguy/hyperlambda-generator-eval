import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "artistId" not in args:
        raise HttpError(400, "missing required argument: artistId")
    if "name" not in args:
        raise HttpError(400, "missing required argument: name")

    artist_id = args["artistId"]
    name = args["name"]

    if isinstance(artist_id, bool) or not isinstance(artist_id, int):
        raise HttpError(400, "artistId must be an integer")
    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")

    with sqlite3.connect(db_path("chinook")) as conn:
        cursor = conn.execute(
            'UPDATE "Artist" SET "Name" = ? WHERE "ArtistId" = ?',
            (name, artist_id),
        )
        conn.commit()

    return {"affected": cursor.rowcount}
