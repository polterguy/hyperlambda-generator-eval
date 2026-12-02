import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    album_id = args.get("albumId")
    if album_id is None:
        raise HttpError(400, "Missing required argument: albumId")
    if isinstance(album_id, bool) or not isinstance(album_id, int):
        try:
            album_id = int(album_id)
        except (TypeError, ValueError):
            raise HttpError(400, "albumId must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            'SELECT AVG("Milliseconds") FROM "Track" WHERE "AlbumId" = ?',
            (album_id,),
        )
        avg = cursor.fetchone()[0]
    finally:
        conn.close()

    average = int(avg) if avg is not None else None
    return {"average": average}
