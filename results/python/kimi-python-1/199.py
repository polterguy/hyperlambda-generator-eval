import sqlite3
from runtime import HttpError, db_path


def handle(args, request, response):
    artist_id = args.get("artistId")
    if isinstance(artist_id, bool) or not isinstance(artist_id, int):
        raise HttpError(400, "argument 'artistId' is required and must be an integer")

    name = args.get("name")
    if not isinstance(name, str):
        raise HttpError(400, "argument 'name' is required and must be a string")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            "UPDATE Artist SET Name = ? WHERE ArtistId = ?",
            (name, artist_id),
        )
        conn.commit()
        affected = cursor.rowcount
    finally:
        conn.close()

    return {"affected": affected}
