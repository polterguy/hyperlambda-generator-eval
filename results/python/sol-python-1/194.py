import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    genre_id = args.get("genreId")
    if type(genre_id) is not int:
        raise HttpError(400, "genreId must be an integer.")

    # Values outside SQLite's signed 64-bit integer range cannot match GenreId.
    if not -(2**63) <= genre_id < 2**63:
        return {"count": 0}

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        (count,) = connection.execute(
            'SELECT COUNT(*) FROM "Track" WHERE "GenreId" = ?',
            (genre_id,),
        ).fetchone()

    return {"count": count}
