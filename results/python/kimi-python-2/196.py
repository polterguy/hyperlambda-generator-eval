import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "albumId" not in args:
        raise HttpError(400, "Missing mandatory argument: albumId")

    album_id = args["albumId"]
    if isinstance(album_id, bool) or not isinstance(album_id, int):
        raise HttpError(400, "Argument albumId must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            'SELECT AVG("Milliseconds") FROM "Track" WHERE "AlbumId" = ?',
            (album_id,),
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    average = row[0] if row else None
    if average is None:
        return {"average": None}

    return {"average": int(average)}
