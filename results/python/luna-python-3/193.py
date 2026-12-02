from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    min_albums = args.get("minAlbums")
    if not isinstance(min_albums, int) or isinstance(min_albums, bool):
        raise HttpError(400, "minAlbums must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT ArtistId, COUNT(*) AS albums
            FROM Album
            GROUP BY ArtistId
            HAVING COUNT(*) >= ?
            ORDER BY albums DESC
            """,
            (min_albums,),
        ).fetchall()
        return {"albums": [dict(row) for row in rows]}
    finally:
        conn.close()
