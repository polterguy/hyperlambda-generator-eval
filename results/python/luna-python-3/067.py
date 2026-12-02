import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    album_id = args.get("albumId")
    if isinstance(album_id, bool) or not isinstance(album_id, int):
        raise HttpError(400, "albumId must be an integer")
    if not -(2**63) <= album_id < 2**63:
        raise HttpError(400, "albumId is outside the supported integer range")

    with sqlite3.connect(db_path("chinook")) as conn:
        row = conn.execute(
            "SELECT COUNT(*) FROM Track WHERE AlbumId = ?",
            (album_id,),
        ).fetchone()

    return {"tracks": row[0]}
