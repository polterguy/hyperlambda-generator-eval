from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    genre_id = args.get("genreId")
    if genre_id is None:
        raise HttpError(400, "Missing required argument: genreId")
    if isinstance(genre_id, bool) or not isinstance(genre_id, int):
        try:
            genre_id = int(genre_id)
        except (TypeError, ValueError):
            raise HttpError(400, "Invalid argument: genreId must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cur = conn.execute('SELECT COUNT(*) FROM "Track" WHERE "GenreId" = ?', (genre_id,))
        count = cur.fetchone()[0]
    finally:
        conn.close()

    return {"count": count}
