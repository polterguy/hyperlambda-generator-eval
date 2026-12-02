from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    album_id = args.get("albumId")
    if isinstance(album_id, bool) or not isinstance(album_id, int):
        raise HttpError(400, "albumId must be an integer")

    with sqlite3.connect(db_path("chinook")) as conn:
        row = conn.execute(
            "SELECT AVG(Milliseconds) FROM Track WHERE AlbumId = ?",
            (album_id,),
        ).fetchone()

    average = int(row[0]) if row and row[0] is not None else None
    return {"average": average}
