import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    genre_id = args.get("genreId")

    if genre_id is None:
        raise HttpError(400, "Missing required argument: genreId")

    # Accept ints and integer-like strings; reject bools and everything else.
    if isinstance(genre_id, bool):
        raise HttpError(400, "Argument genreId must be an integer")
    if isinstance(genre_id, int):
        value = genre_id
    elif isinstance(genre_id, str):
        try:
            value = int(genre_id.strip())
        except ValueError:
            raise HttpError(400, "Argument genreId must be an integer")
    else:
        raise HttpError(400, "Argument genreId must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        row = conn.execute(
            'SELECT COUNT(*) FROM "Track" WHERE "GenreId" = ?', (value,)
        ).fetchone()
    finally:
        conn.close()

    return {"count": row[0]}
