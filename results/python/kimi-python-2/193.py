import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minAlbums" not in args:
        raise HttpError(400, "missing required argument 'minAlbums'")

    raw = args["minAlbums"]
    if isinstance(raw, bool):
        raise HttpError(400, "argument 'minAlbums' must be an integer")
    try:
        min_albums = int(raw)
    except (TypeError, ValueError):
        raise HttpError(400, "argument 'minAlbums' must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            """
            SELECT ArtistId, COUNT(*) AS albums
            FROM Album
            GROUP BY ArtistId
            HAVING COUNT(*) >= ?
            ORDER BY albums DESC
            """,
            (min_albums,),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [{"ArtistId": artist_id, "albums": albums} for artist_id, albums in rows]
