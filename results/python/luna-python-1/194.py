from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    genre_id = args.get("genreId")
    if isinstance(genre_id, bool) or not isinstance(genre_id, int):
        raise HttpError(400, "genreId must be an integer")

    with sqlite3.connect(db_path("chinook")) as conn:
        row = conn.execute(
            'SELECT COUNT(*) FROM "Track" WHERE "GenreId" = ?',
            (genre_id,),
        ).fetchone()

    return {"count": row[0]}
