import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Invalid arguments")

    if "genreId" not in args:
        raise HttpError(400, "Missing required argument: genreId")

    genre_id = args["genreId"]

    # Accept a real integer (bools excluded) or an integer-valued string.
    if isinstance(genre_id, bool):
        raise HttpError(400, "genreId must be an integer")
    if isinstance(genre_id, int):
        pass
    elif isinstance(genre_id, str):
        try:
            genre_id = int(genre_id.strip())
        except ValueError:
            raise HttpError(400, "genreId must be an integer")
    else:
        raise HttpError(400, "genreId must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cur = conn.execute(
            'SELECT COUNT(*) FROM "Track" WHERE "GenreId" = ?',
            (genre_id,),
        )
        count = cur.fetchone()[0]
    finally:
        conn.close()

    log("info", "Counted tracks by genre", genreId=genre_id, count=count)

    return {"count": count}
