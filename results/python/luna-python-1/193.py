import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minAlbums" not in args:
        raise HttpError(400, "Missing required argument: minAlbums")

    min_albums = args["minAlbums"]
    if isinstance(min_albums, bool) or not isinstance(min_albums, int):
        raise HttpError(400, "minAlbums must be an integer")

    with sqlite3.connect(db_path("chinook")) as conn:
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

    return [{"ArtistId": artist_id, "albums": albums} for artist_id, albums in rows]
