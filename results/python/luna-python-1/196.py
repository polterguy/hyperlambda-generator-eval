import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    album_id = args.get("albumId")
    if isinstance(album_id, bool) or not isinstance(album_id, int):
        raise HttpError(400, "albumId must be an integer")

    with sqlite3.connect(db_path("chinook")) as conn:
        row = conn.execute(
            'SELECT AVG("Milliseconds") FROM "Track" WHERE "AlbumId" = ?',
            (album_id,),
        ).fetchone()

    return {"average": int(row[0]) if row[0] is not None else None}
