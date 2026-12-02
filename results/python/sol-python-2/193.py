import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    min_albums = args.get("minAlbums")
    if type(min_albums) is not int:
        raise HttpError(400, "minAlbums is required and must be an integer")

    # SQLite counts cannot exceed the maximum signed 64-bit integer.
    if min_albums > (1 << 63) - 1:
        return []

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        rows = connection.execute(
            """
            SELECT ArtistId, COUNT(*) AS albums
            FROM Album
            GROUP BY ArtistId
            HAVING COUNT(*) >= ?
            ORDER BY albums DESC, ArtistId ASC
            """,
            (max(0, min_albums),),
        )
        return [
            {"ArtistId": artist_id, "albums": albums}
            for artist_id, albums in rows
        ]
