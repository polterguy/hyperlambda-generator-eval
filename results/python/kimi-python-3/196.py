import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "albumId" not in args:
        raise HttpError(400, "Missing required argument: albumId")

    album_id = args["albumId"]
    if isinstance(album_id, bool):
        raise HttpError(400, "albumId must be an integer")
    if isinstance(album_id, str):
        try:
            album_id = int(album_id.strip())
        except ValueError:
            raise HttpError(400, "albumId must be an integer")
    elif isinstance(album_id, float):
        if not album_id.is_integer():
            raise HttpError(400, "albumId must be an integer")
        album_id = int(album_id)
    if not isinstance(album_id, int):
        raise HttpError(400, "albumId must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        row = conn.execute(
            'SELECT AVG("Milliseconds") FROM "Track" WHERE "AlbumId" = ?',
            (album_id,),
        ).fetchone()
    finally:
        conn.close()

    avg = row[0] if row else None
    average = int(avg) if avg is not None else None

    return {"average": average}
