import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Invalid arguments")

    if "artistId" not in args:
        raise HttpError(400, "Missing required argument: artistId")
    artist_id = args["artistId"]
    if isinstance(artist_id, bool) or not isinstance(artist_id, int):
        raise HttpError(400, "Argument artistId must be an integer")

    if "name" not in args:
        raise HttpError(400, "Missing required argument: name")
    name = args["name"]
    if not isinstance(name, str):
        raise HttpError(400, "Argument name must be a string")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cur = conn.execute(
            'UPDATE "Artist" SET "Name" = ? WHERE "ArtistId" = ?',
            (name, artist_id),
        )
        conn.commit()
        affected = cur.rowcount
    finally:
        conn.close()

    return {"affected": affected}
