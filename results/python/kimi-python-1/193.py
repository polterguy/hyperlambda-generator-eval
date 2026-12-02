import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minAlbums" not in args:
        raise HttpError(400, "Missing mandatory argument: minAlbums")

    min_albums = args["minAlbums"]
    if isinstance(min_albums, bool):
        raise HttpError(400, "Argument minAlbums must be an integer")
    if isinstance(min_albums, str):
        try:
            min_albums = int(min_albums.strip())
        except ValueError:
            raise HttpError(400, "Argument minAlbums must be an integer")
    if not isinstance(min_albums, int):
        raise HttpError(400, "Argument minAlbums must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            """
            SELECT ArtistId, COUNT(*) AS albums
            FROM Album
            GROUP BY ArtistId
            HAVING COUNT(*) >= ?
            ORDER BY albums DESC, ArtistId
            """,
            (min_albums,),
        )
        return [
            {"ArtistId": artist_id, "albums": albums}
            for artist_id, albums in cursor.fetchall()
        ]
    finally:
        conn.close()
